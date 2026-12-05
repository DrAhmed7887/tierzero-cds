"""Offline benchmark: TierZero (Relate graph) vs flat pairwise baseline vs context-only ablation."""
from __future__ import annotations

import json
import math
import statistics
import tempfile
from pathlib import Path

from . import AS_OF, EVAL_DIR
from . import ontology as O
from .baseline import FlatPairwiseBaseline
from .engine import HoldQueue, TierZeroEngine, P1, PASSIVE, NONE
from .graph_store import TierZeroGraphStore
from .scenarios import build_context

VIGNETTES = EVAL_DIR / "vignettes.json"
RESULTS = EVAL_DIR / "results.json"
TIMING = EVAL_DIR / "timing.json"
LATENCY_BAND_MS = dict(median_upper_bound_ms=5.0, p95_upper_bound_ms=5.0, band_label="< 5 ms",
                       note="Deterministic sub-5 ms median/p95 band on local warm runs; ephemeral wall-clock timing is written separately to eval/timing.json (gitignored) so eval/results.json stays byte-for-byte deterministic across re-runs.")
SECONDS_PER_AVOIDED_MODAL = 30


def wilson(k: int, n: int, z: float = 1.96) -> dict:
    if n == 0:
        return dict(k=k, n=n, rate=None, lo=None, hi=None)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return dict(k=k, n=n, rate=round(p, 4), lo=round(max(0.0, c - h), 4), hi=round(min(1.0, c + h), 4))


def _pct(x):
    return None if x is None else round(100 * x, 1)


def run_with_timing(write: bool = True, write_timing: bool | None = None) -> tuple[dict, dict]:
    """Run the benchmark; return (deterministic results, ephemeral wall-clock timing).

    eval/results.json holds only deterministic fields; timing goes to gitignored eval/timing.json.
    """
    data = json.loads(VIGNETTES.read_text())
    vs = data["vignettes"]
    flat = FlatPairwiseBaseline()
    rows, lat = [], []
    with tempfile.TemporaryDirectory() as td:
        store = TierZeroGraphStore(str(Path(td) / "benchmark.rl"))
        tz, ablate = TierZeroEngine(store), TierZeroEngine(store, enforce_lab_integrity=False)
        hq = HoldQueue(store, clock=lambda: AS_OF)
        for v in vs:
            store.record_encounter(build_context(v["id"], v))
        for v in vs:
            exp = v["expected"]
            r = tz.evaluate(v["id"], hold_queue=hq)
            lat.append(r.latency_ms)
            ab = ablate.evaluate(v["id"])
            b = flat.evaluate_drugs([O.DRUG_BY_NAME[d] for d in v["drugs"]])
            p1_haz = {a.hazard_id for a in r.assessments if a.priority == P1}
            hz = exp["hazard"]
            fault_ok = exp["fault"] is None or any(a.hazard_id == hz and a.fault == exp["fault"] and a.control_tier == exp["control_tier"] for a in r.assessments)
            rows.append(dict(
                id=v["id"], stratum=v["stratum"], domain=v["domain"], expected=exp["priority"], expected_hazard=hz, expected_fault=exp["fault"],
                tz_priority=r.final_priority, tz_hazards=r.hazard_ids(), tz_fault=sorted(set(r.faults)), tz_hold=bool(r.hold_id),
                tz_hazard_found=(hz in r.hazard_ids()) if hz else not r.assessments, tz_p1_hazard=hz in p1_haz, tz_fault_ok=fault_ok,
                tz_ok=(r.final_priority == exp["priority"] and fault_ok and (hz is None or hz in r.hazard_ids())),
                base_alert=b.interruptive, base_hazard_hit=(hz in b.hazard_ids()) if hz else False,
                abl_priority=ab.final_priority))
        audit_ok = store.verify_audit_chain()
        holds = len(store.open_holds())
        store.close()

    S = lambda s: [x for x in rows if x["stratum"] == s]
    p1, safe, trap, p2 = S("priority1"), S("context_safe"), S("adversarial_trap"), S("priority2")
    gold_p1 = p1 + trap
    silent = lambda key, xs: sum(1 for x in xs if x[key] in (PASSIVE, NONE))
    domains = {}
    for d in sorted({x["domain"] for x in p1}):
        xs = [x for x in p1 if x["domain"] == d]
        domains[d] = dict(n=len(xs), tierzero=sum(x["tz_p1_hazard"] for x in xs), flat_baseline=sum(x["base_alert"] for x in xs))
    tz_pop_safe, fl_pop_safe = sum(x["tz_priority"] == P1 for x in safe), sum(x["base_alert"] for x in safe)
    tz_pop_all, fl_pop_all = sum(x["tz_priority"] == P1 for x in rows), sum(x["base_alert"] for x in rows)
    tz_any_all = sum(x["tz_priority"] in (P1, "PRIORITY_2_ADVISORY") for x in rows)
    modals_avoided_per100_safe = 100 * (fl_pop_safe - tz_pop_safe) / len(safe)
    modals_avoided_per100_mix = 100 * (fl_pop_all - tz_pop_all) / len(rows)
    srt = sorted(lat)
    res = dict(
        meta=dict(n=len(rows), source_type=data["metadata"]["source_type"], contains_patient_data=False, as_of=AS_OF,
                  strata={k: len(S(k)) for k in ["priority1", "context_safe", "adversarial_trap", "priority2"]},
                  engine="relate-db (embedded Rust/PyO3), Cypher traversals over a .rl store; flat baseline is pure Python",
                  gold_labels="authored independently in eval/make_vignettes.py; self-consistency benchmark, not clinical validation"),
        priority1_catch=dict(tierzero=wilson(sum(x["tz_p1_hazard"] and x["tz_priority"] == P1 for x in p1), len(p1)),
                             flat_baseline=wilson(sum(x["base_alert"] for x in p1), len(p1)), by_domain=domains),
        priority1_silent_drop=dict(scope="priority1 + adversarial_trap gold-P1 cases", n=len(gold_p1),
                                   tierzero=wilson(silent("tz_priority", gold_p1), len(gold_p1)),
                                   flat_baseline_no_alert=wilson(sum(not x["base_alert"] for x in gold_p1), len(gold_p1)),
                                   context_only_ablation=wilson(silent("abl_priority", gold_p1), len(gold_p1)),
                                   every_tierzero_p1_in_hold_queue=all(x["tz_hold"] for x in rows if x["tz_priority"] == P1), holds_opened=holds),
        fail_closed_traps=dict(n=len(trap), tierzero=wilson(sum(x["tz_ok"] for x in trap), len(trap)),
                               flat_baseline=wilson(0, len(trap)),
                               context_only_ablation_silent_downgrades=wilson(silent("abl_priority", trap), len(trap)),
                               by_fault={f: wilson(sum(x["tz_ok"] for x in trap if x["expected_fault"] == f), sum(1 for x in trap if x["expected_fault"] == f))
                                         for f in ["STALE_LAB", "UNIT_MISMATCH", "MISSING_LAB"]},
                               note="Flat baseline has no lab layer, so it cannot identify a lab-integrity fault by construction."),
        context_safe_popups=dict(n=len(safe), tierzero=wilson(tz_pop_safe, len(safe)), flat_baseline=wilson(fl_pop_safe, len(safe)),
                                 interruptive_alert_reduction_pct=_pct((fl_pop_safe - tz_pop_safe) / fl_pop_safe) if fl_pop_safe else None,
                                 tierzero_passive_notes=sum(x["tz_priority"] == PASSIVE for x in safe)),
        all_vignettes_alert_load=dict(n=len(rows), tierzero_modal_p1=tz_pop_all, tierzero_modal_plus_inline_p2=tz_any_all, flat_modal=fl_pop_all,
                                      note="Priority-2 advisories are non-modal inline banners; counted separately."),
        priority2=dict(n=len(p2), tierzero_exact=wilson(sum(x["tz_ok"] for x in p2), len(p2))),
        overall_exact_match=wilson(sum(x["tz_ok"] for x in rows), len(rows)),
        mismatches=[x["id"] for x in rows if not x["tz_ok"]],
        review_time_model=dict(assumption=f"MODELLED at {SECONDS_PER_AVOIDED_MODAL} s per avoided false-positive modal; NOT a live hospital time-motion study",
                               seconds_per_avoided_modal=SECONDS_PER_AVOIDED_MODAL,
                               avoided_modals_per_100_context_safe_orders=round(modals_avoided_per100_safe, 1),
                               minutes_saved_per_100_context_safe_orders=round(modals_avoided_per100_safe * SECONDS_PER_AVOIDED_MODAL / 60, 1),
                               avoided_modals_per_100_orders_at_benchmark_mix=round(modals_avoided_per100_mix, 1),
                               minutes_saved_per_100_orders_at_benchmark_mix=round(modals_avoided_per100_mix * SECONDS_PER_AVOIDED_MODAL / 60, 1)),
        latency_band_ms=LATENCY_BAND_MS,
        audit_chain_valid=audit_ok,
        cases=rows)
    median, p95, mx = round(statistics.median(lat), 2), round(srt[int(0.95 * (len(srt) - 1))], 2), round(srt[-1], 2)
    timing = dict(median_ms=median, p95_ms=p95, max_ms=mx, n=len(lat),
                  within_sub5ms_band=bool(median < LATENCY_BAND_MS["median_upper_bound_ms"] and p95 < LATENCY_BAND_MS["p95_upper_bound_ms"]),
                  note="end-to-end per order set incl. context load, 3-5 Cypher traversals and hold-queue write; local warm run")
    if write:
        RESULTS.write_text(json.dumps(res, indent=1) + "\n")
    if write if write_timing is None else write_timing:
        TIMING.write_text(json.dumps(timing, indent=1) + "\n")
    return res, timing


def run(write: bool = True) -> dict:
    """Backward-compatible: returns deterministic results only (timing still written to eval/timing.json when write=True)."""
    return run_with_timing(write=write)[0]


def load_timing() -> dict | None:
    return json.loads(TIMING.read_text()) if TIMING.exists() else None


def summary(r: dict, timing: dict | None = None) -> str:
    f = lambda w: f"{w['k']}/{w['n']} = {_pct(w['rate'])}% (95% CI {_pct(w['lo'])}-{_pct(w['hi'])}%)"
    p1, sd, tr, cs, rt, lb = r["priority1_catch"], r["priority1_silent_drop"], r["fail_closed_traps"], r["context_safe_popups"], r["review_time_model"], r["latency_band_ms"]
    timing = timing or load_timing()
    live = f" (latest warm run: {timing['median_ms']:.2f} / {timing['p95_ms']:.2f} ms, max {timing['max_ms']:.2f} ms)" if timing else ""
    L = [f"TierZero CDS benchmark: n={r['meta']['n']} curated FDA/RxNorm/Beers-aligned test vignettes (no patient data)",
         "| Metric | TierZero (Relate) | Flat pairwise baseline |", "|---|---|---|",
         f"| Priority-1 catch ({p1['tierzero']['n']} cases) | {f(p1['tierzero'])} | {f(p1['flat_baseline'])} |",
         f"| Priority-1 silent drops ({sd['n']} gold-P1 cases) | {f(sd['tierzero'])} | {f(sd['flat_baseline_no_alert'])} (no alert) |",
         f"| Fail-closed trap catch ({tr['n']} traps) | {f(tr['tierzero'])} | {f(tr['flat_baseline'])} |",
         f"| Modal pop-ups on context-safe orders ({cs['n']}) | {f(cs['tierzero'])} | {f(cs['flat_baseline'])} |",
         f"| Interruptive alert reduction (context-safe) | {cs['interruptive_alert_reduction_pct']}% | - |",
         f"| Context-only ablation silent drops on gold-P1 | {f(sd['context_only_ablation'])} | - |",
         f"| Exact-match vs gold, all {r['meta']['n']} | {f(r['overall_exact_match'])} | - |",
         f"| Modelled review time saved / 100 context-safe orders | {rt['minutes_saved_per_100_context_safe_orders']} min ({rt['seconds_per_avoided_modal']} s per avoided modal; modelled) | - |",
         f"| Latency per order set (median / p95) | {lb['band_label']} median / p95{live} | - |",
         f"All TierZero Priority-1 results placed in hold queue: {sd['every_tierzero_p1_in_hold_queue']}; audit chain valid: {r['audit_chain_valid']}; mismatches: {r['mismatches'] or 'none'}"]
    return "\n".join(L)
