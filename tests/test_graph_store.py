"""Tests for the embedded Relate by Neo4j (.rl) graph store and Markdown vault export."""
from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from tierzero import AS_OF, RL_PATH, VAULT_DIR
from tierzero import ontology as O
from tierzero.graph_store import TierZeroGraphStore
from tierzero.scenarios import SCENARIOS, build_context


def test_relate_store_seeds_full_ontology_in_memory():
    with TierZeroGraphStore(":memory:") as store:
        counts = store.counts()
        assert counts["Drug"] == len(O.DRUGS)
        assert counts["DrugClass"] == len(O.CLASSES)
        assert counts["Hazard"] == len(O.HAZARDS)
        assert counts["HazardousSituation"] == len(O.HAZARDS)
        assert counts["Harm"] == len(O.HAZARDS)
        assert counts["ControlMeasure"] == len(O.CONTROLS)
        assert counts["LabTest"] == len(O.LABS)
        assert counts["IS_A"] >= 100


def test_relate_rl_file_persists_and_reloads_encounter(tmp_path: Path):
    rl_file = tmp_path / "persist.rl"
    with TierZeroGraphStore(str(rl_file)) as store:
        store.record_encounter(build_context("v-persist", SCENARIOS[0], AS_OF))
        n_before = store.counts()["relationships"]

    assert rl_file.exists()
    assert rl_file.stat().st_size > 0

    with TierZeroGraphStore(str(rl_file)) as reopened:
        assert reopened.counts()["relationships"] == n_before
        ctx = reopened.load_context("v-persist")
        assert ctx.visit_id == "v-persist"
        assert len(ctx.orders) == 2
        assert len(ctx.labs) == 2


def test_cypher_multihop_is_a_ontology_traversal():
    with TierZeroGraphStore(":memory:") as store:
        rows = store.q(
            "MATCH (d:Drug {generic_name: $name})-[:IS_A*1..4]->(c:DrugClass) "
            "RETURN c.concept_id AS cid ORDER BY cid",
            {"name": "spironolactone"},
        )
        cids = [r["cid"] for r in rows]
        assert "CLS_MRA" in cids
        assert "CLS_KSPARING" in cids


def test_markdown_vault_export_contains_frontmatter_and_wikilinks(tmp_path: Path):
    vault_dir = tmp_path / "vault"
    with TierZeroGraphStore(":memory:") as store:
        store.record_encounter(build_context("v-vault", SCENARIOS[1], AS_OF))
        page_count = store.export_vault(vault_dir)

    assert page_count >= 180
    drug_md = vault_dir / "drug-lisinopril.md"
    assert drug_md.exists()
    text = drug_md.read_text(encoding="utf-8")
    assert text.startswith("---\ntype: Drug\n")
    assert "[[class-acei]]" in text
    assert "`IS_A`" in text


def test_committed_store_and_vault_exist(tmp_path):
    assert RL_PATH.exists() and RL_PATH.stat().st_size > 50_000
    assert VAULT_DIR.exists()
    md_files = list(VAULT_DIR.glob("*.md"))
    assert len(md_files) >= 200

    # read_only=True opens the committed .rl in place: no seeding, no writes, file bytes identical after close.
    sha_before = hashlib.sha256(RL_PATH.read_bytes()).hexdigest()
    with TierZeroGraphStore(str(RL_PATH), read_only=True) as store:
        assert store.read_only is True
        counts = store.counts()
        assert counts["Drug"] == len(O.DRUGS)
        assert counts["Visit"] == 24
        assert counts["Hold"] >= 20
        assert store.verify_audit_chain() is True
        with pytest.raises(Exception):
            store.q("CREATE (:ShouldNotPersist {x: 1})")
    assert hashlib.sha256(RL_PATH.read_bytes()).hexdigest() == sha_before

    with pytest.raises(FileNotFoundError):
        TierZeroGraphStore(str(tmp_path / "missing.rl"), read_only=True)
    assert not (tmp_path / "missing.rl").exists()
