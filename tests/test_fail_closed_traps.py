"""Tests for fail-closed lab integrity traps (stale >24h, unit mismatch, missing lab) and ablation proof."""
from __future__ import annotations

import pytest

from tierzero import AS_OF
from tierzero import ontology as O
from tierzero.engine import P1, PASSIVE, TierZeroEngine, validate_lab
from tierzero.exceptions import MissingLabError, StaleLabCacheError, UnitMismatchError
from tierzero.graph_store import TierZeroGraphStore
from tierzero.models import LabObservation
from tierzero.scenarios import SCENARIOS, build_context, inject_fault, lab


def _eval_fault(scenario_idx: int, fault_kind: str, enforce: bool = True):
    spec, effective = inject_fault(SCENARIOS[scenario_idx], fault_kind)
    with TierZeroGraphStore(":memory:") as store:
        store.record_encounter(build_context(f"f-{scenario_idx}-{fault_kind}", spec, AS_OF))
        res = TierZeroEngine(store, enforce_lab_integrity=enforce).evaluate(f"f-{scenario_idx}-{fault_kind}")
    return res, effective


def test_stale_lab_over_24h_blocks_downgrade_with_tier2_hold():
    res, effective = _eval_fault(0, "stale")
    assert effective is True
    assert res.final_priority == P1
    assert res.assessments[0].fault == "STALE_LAB"
    assert res.assessments[0].control_tier == "TIER_2_HARD_STOP_HOLD"
    assert "StaleLabCacheError" in res.assessments[0].rationale


def test_unit_mismatch_triggers_tier1_structural_interlock():
    res, effective = _eval_fault(0, "unit")
    assert effective is True
    assert res.final_priority == P1
    assert res.assessments[0].fault == "UNIT_MISMATCH"
    assert res.assessments[0].control_tier == "TIER_1_BLOCK_INVALID_UNIT"
    assert "UnitMismatchError" in res.assessments[0].rationale


def test_missing_required_lab_blocks_blind_mean_imputation():
    res, effective = _eval_fault(0, "missing")
    assert effective is True
    assert res.final_priority == P1
    assert res.assessments[0].fault == "MISSING_LAB"
    assert res.assessments[0].control_tier == "TIER_2_MANUAL_LAB_HOLD"
    assert "MissingLabError" in res.assessments[0].rationale


def test_context_only_ablation_silently_downgrades_missing_lab_proving_fail_closed_value():
    res_safe, _ = _eval_fault(0, "missing", enforce=True)
    res_ablation, _ = _eval_fault(0, "missing", enforce=False)
    assert res_safe.final_priority == P1
    assert res_ablation.final_priority == PASSIVE


def test_fault_precedence_prefers_unit_mismatch_over_stale_and_missing():
    spec = dict(
        age_years=68,
        drugs=["lisinopril", "spironolactone"],
        labs=[lab(O.K, 4.1, age_h=30.0, unit="mg/dL")],  # unit mismatch + stale + eGFR missing
        allergies=[],
    )
    with TierZeroGraphStore(":memory:") as store:
        store.record_encounter(build_context("prec", spec, AS_OF))
        res = TierZeroEngine(store).evaluate("prec")
    assert res.final_priority == P1
    assert res.assessments[0].fault == "UNIT_MISMATCH"
    assert res.assessments[0].control_tier == "TIER_1_BLOCK_INVALID_UNIT"


def test_validate_lab_raises_typed_exceptions():
    fresh = {O.K: LabObservation(O.K, 4.2, "mmol/L", "2026-12-01T10:00:00+00:00")}
    assert validate_lab(fresh, O.K, AS_OF) == pytest.approx(4.2)

    with pytest.raises(MissingLabError):
        validate_lab({}, O.K, AS_OF)
    with pytest.raises(UnitMismatchError):
        validate_lab({O.K: LabObservation(O.K, 16.0, "mg/dL", "2026-12-01T10:00:00+00:00")}, O.K, AS_OF)
    with pytest.raises(StaleLabCacheError):
        validate_lab({O.K: LabObservation(O.K, 4.2, "mmol/L", "2026-11-29T10:00:00+00:00")}, O.K, AS_OF)


def test_inject_fault_does_not_mutate_original_scenario_dict():
    original_unit = SCENARIOS[0]["labs"][0]["unit"]
    original_age = SCENARIOS[0]["labs"][0]["age_hours"]
    mutated, _ = inject_fault(SCENARIOS[0], "unit")
    assert mutated["labs"][0]["unit"] == "mg/dL"
    assert SCENARIOS[0]["labs"][0]["unit"] == original_unit
    assert SCENARIOS[0]["labs"][0]["age_hours"] == original_age
