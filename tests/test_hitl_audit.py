"""Tests for the HITL pharmacist override gate, append-only SHA-256 audit chain, and undo trail."""
from __future__ import annotations

from pathlib import Path

import pytest

from tierzero import AS_OF
from tierzero.engine import HoldQueue, TierZeroEngine
from tierzero.exceptions import OverrideGateError
from tierzero.graph_store import TierZeroGraphStore
from tierzero.scenarios import SCENARIOS, build_context


def _setup_held_order(store: TierZeroGraphStore):
    hq = HoldQueue(store, clock=lambda: AS_OF)
    store.record_encounter(build_context("v-hold", SCENARIOS[1], AS_OF))
    res = TierZeroEngine(store).evaluate("v-hold", hold_queue=hq)
    return hq, res


def test_priority1_order_opens_hold_and_blocks_finalization_until_approved():
    with TierZeroGraphStore(":memory:") as store:
        hq, res = _setup_held_order(store)
        assert res.hold_id == "HOLD-v-hold"
        assert hq.status(res.hold_id) == "PENDING"
        assert hq.order_finalizable(res.hold_id) is False


def test_override_gate_rejects_blank_pharmacist_short_rationale_and_bad_action():
    with TierZeroGraphStore(":memory:") as store:
        hq, res = _setup_held_order(store)
        with pytest.raises(OverrideGateError, match="pharmacist_id"):
            hq.submit_decision(res.hold_id, "   ", "APPROVE_OVERRIDE", "Attending consulted; repeat potassium stat.")
        with pytest.raises(OverrideGateError, match="12 characters"):
            hq.submit_decision(res.hold_id, "RPh-402", "APPROVE_OVERRIDE", "ok")
        with pytest.raises(OverrideGateError, match="action must be"):
            hq.submit_decision(res.hold_id, "RPh-402", "FORCE_SKIP", "Valid long clinical rationale text here.")
        with pytest.raises(OverrideGateError, match="unknown hold"):
            hq.submit_decision("HOLD-missing", "RPh-402", "APPROVE_OVERRIDE", "Valid long clinical rationale text here.")


def test_approve_undo_reject_lifecycle_maintains_append_only_sha256_chain(tmp_path: Path):
    rl_path = tmp_path / "audit.rl"
    with TierZeroGraphStore(str(rl_path)) as store:
        hq, res = _setup_held_order(store)
        hid = res.hold_id

        e0 = hq.submit_decision(hid, "RPh-402", "APPROVE_OVERRIDE", "Attending confirmed potassium repeat stat.")
        assert e0["seq"] == 0
        assert hq.status(hid) == "APPROVED_OVERRIDE"
        assert hq.order_finalizable(hid) is True

        # Double-decision before undo is rejected
        with pytest.raises(OverrideGateError, match="undo first"):
            hq.submit_decision(hid, "RPh-402", "REJECT_ORDER", "Trying to overwrite prior decision directly.")

        # Undo appends a new node without deleting entry #0
        e1 = hq.undo_decision(hid, "RPh-402", "Repeat K+ returned 5.9 mmol/L; re-locking order.")
        assert e1["seq"] == 1
        assert e1["target_seq"] == 0
        assert hq.status(hid) == "PENDING"
        assert hq.order_finalizable(hid) is False

        # Re-decide as REJECT_ORDER
        e2 = hq.submit_decision(hid, "RPh-402", "REJECT_ORDER", "Held spironolactone and ibuprofen due to K+ 5.9.")
        assert e2["seq"] == 2
        assert hq.status(hid) == "ORDER_REJECTED"
        assert hq.order_finalizable(hid) is False
        assert store.verify_audit_chain() is True

    # Reload from disk (.rl) and confirm full hash-chained audit trail survived persistence
    with TierZeroGraphStore(str(rl_path)) as reopened:
        entries = reopened.audit_entries("HOLD-v-hold")
        assert len(entries) == 3
        assert [e["kind"] for e in entries] == ["DECISION", "UNDO", "DECISION"]
        assert reopened.verify_audit_chain() is True


def test_tampering_with_audit_node_invalidates_hash_chain():
    with TierZeroGraphStore(":memory:") as store:
        hq, res = _setup_held_order(store)
        hq.submit_decision(res.hold_id, "RPh-402", "APPROVE_OVERRIDE", "Clinical rationale documented in chart.")
        assert store.verify_audit_chain() is True

        # Mutate stored rationale directly in graph -> hash chain check must detect tampering
        store.q("MATCH (o:OverrideDecision {seq: 0}) SET o.rationale = 'Tampered rationale text'")
        assert store.verify_audit_chain() is False
