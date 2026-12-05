"""Tests for all four medication-safety domains, anti-alert-fatigue downgrade, and ISO 14971 / SFMEA scoring."""
from __future__ import annotations

import pytest

from tierzero import AS_OF
from tierzero import ontology as O
from tierzero.engine import (
    NONE,
    P1,
    P2,
    PASSIVE,
    TierZeroEngine,
    iso14971,
    rpn,
)
from tierzero.graph_store import TierZeroGraphStore
from tierzero.scenarios import SCENARIOS, build_context, lab


def _eval(spec: dict, vid: str = "test-v"):
    with TierZeroGraphStore(":memory:") as store:
        store.record_encounter(build_context(vid, spec, AS_OF))
        return TierZeroEngine(store).evaluate(vid)


def test_context_safe_raas_ksparing_downgraded_to_passive_note():
    res = _eval(SCENARIOS[0], "s1-safe")
    assert res.final_priority == PASSIVE
    assert not res.interruptive
    assert res.assessments[0].hazard_id == "HZ_RAAS_KSP"
    assert res.assessments[0].control_tier == "DOWNGRADED_PASSIVE_NOTE"
    assert res.assessments[0].iso_risk < O.RISK_ACCEPT


def test_triple_whammy_hyperkalaemia_triggers_priority1_hard_stop():
    res = _eval(SCENARIOS[1], "s2-triple")
    assert res.final_priority == P1
    assert res.interruptive
    hids = set(res.hazard_ids())
    assert "HZ_TRIPLE_WHAMMY" in hids
    assert "HZ_RAAS_KSP" in hids
    tw = next(a for a in res.assessments if a.hazard_id == "HZ_TRIPLE_WHAMMY")
    assert tw.control_tier == "TIER_2_PROTECTIVE_HARD_STOP"
    assert len(tw.nodes) >= 10
    assert len(tw.edges) >= 12


def test_severe_penicillin_allergy_catches_direct_and_cross_reactive_cephalosporin():
    res = _eval(SCENARIOS[2], "s3-allergy")
    assert res.final_priority == P1
    hids = set(res.hazard_ids())
    assert "HZ_ALLERGY_DIRECT" in hids
    assert "HZ_ALLERGY_CROSS" in hids


def test_mild_allergy_is_priority2_advisory_and_does_not_escalate_cross_reactivity():
    spec = dict(
        age_years=40,
        drugs=["amoxicillin"],
        labs=[],
        allergies=[dict(class_id="CLS_PENICILLINS", severity="mild", reaction="rash")],
    )
    res = _eval(spec, "mild-allergy")
    assert res.final_priority == P2
    assert not res.interruptive
    assert res.hazard_ids() == ["HZ_ALLERGY_DIRECT"]


def test_duplicate_doac_and_renal_contraindication_both_trigger_p1():
    res = _eval(SCENARIOS[3], "s4-dup-doac")
    assert res.final_priority == P1
    hids = set(res.hazard_ids())
    assert "HZ_DUP_ANTICOAG" in hids
    assert "HZ_DABIGATRAN_RENAL" in hids


def test_metformin_renal_contraindication_below_egfr_30():
    res = _eval(SCENARIOS[4], "s5-metformin")
    assert res.final_priority == P1
    assert res.hazard_ids() == ["HZ_METFORMIN_RENAL"]
    assert res.assessments[0].domain == "renal"


def test_metformin_with_fresh_normal_egfr_downgrades_to_passive():
    spec = dict(age_years=60, drugs=["metformin"], labs=[lab(O.EGFR, 72, 2.0)], allergies=[])
    res = _eval(spec, "metformin-safe")
    assert res.final_priority == PASSIVE
    assert not res.interruptive


def test_opioid_benzodiazepine_boxed_warning_is_fixed_p1():
    res = _eval(SCENARIOS[5], "s6-opioid-benzo")
    assert res.final_priority == P1
    assert "HZ_OPIOID_BENZO" in res.hazard_ids()


def test_benign_non_interacting_regimen_returns_no_alert():
    spec = dict(age_years=55, drugs=["atorvastatin", "omeprazole"], labs=[], allergies=[])
    res = _eval(spec, "benign")
    assert res.final_priority == NONE
    assert res.assessments == []


def test_iso14971_and_sfmea_math_exactness():
    p, risk = iso14971(sev=5, p1=0.45, p2=0.45)
    assert p == pytest.approx(0.2025)
    assert risk == pytest.approx(1.0125)
    assert rpn(9, 7, 4) == 252
