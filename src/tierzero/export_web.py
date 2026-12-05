"""Build store/tierzero.rl + store/vault/ and export real engine output to web/data.js."""
from __future__ import annotations

import json
import shutil

from . import AS_OF, RL_PATH, STORE_DIR, VAULT_DIR, WEB_DIR
from . import graph_store as G
from . import ontology as O
from .baseline import FlatPairwiseBaseline
from .engine import HoldQueue, TierZeroEngine
from .graph_store import TierZeroGraphStore
from .scenarios import FAULTS, SCENARIOS, build_context, inject_fault


def build_store(path=RL_PATH, vault=VAULT_DIR) -> dict:
    """Fresh, deterministic store: ontology + 6 scenarios x 4 variants (clean/stale/unit/missing) + holds."""
    path = str(path)
    for f in STORE_DIR.glob(RL_PATH.name + "*") if str(path) == str(RL_PATH) else []:
        f.unlink() if f.is_file() else shutil.rmtree(f)
    store = TierZeroGraphStore(path)
    hq = HoldQueue(store, clock=lambda: AS_OF)
    eng = TierZeroEngine(store)
    results = {}
    for sc in SCENARIOS:
        for kind in ["clean", *FAULTS]:
            spec, effective = inject_fault(sc, kind)
            vid = f"{sc['id']}-{kind}"
            store.record_encounter(build_context(vid, spec))
            results[vid] = (spec, effective, eng.evaluate(vid, hold_queue=hq))
    n_vault = store.export_vault(vault) if vault else 0
    counts = store.counts()
    store.close()
    return dict(results=results, counts=counts, vault_pages=n_vault)


def export_web(results_path=None, timing=None) -> dict:
    from .benchmark import RESULTS, load_timing, run
    bench = json.loads(RESULTS.read_text()) if RESULTS.exists() else run(write=True)
    timing = timing if timing is not None else load_timing()
    latest = None if not timing else {k: timing[k] for k in ["median_ms", "p95_ms", "max_ms", "n", "within_sub5ms_band"]}
    built = build_store()
    flat = FlatPairwiseBaseline()
    scenarios = []
    for sc in SCENARIOS:
        variants = {}
        for kind in ["clean", *FAULTS]:
            spec, effective, res = built["results"][f"{sc['id']}-{kind}"]
            b = flat.evaluate_drugs([O.DRUG_BY_NAME[d] for d in spec["drugs"]])
            variants[kind] = dict(effective=effective, labs=spec["labs"], result=res.to_dict(),
                                  flat=dict(interruptive=b.interruptive,
                                            alerts=[dict(hazard_id=h, drugs=[O.DRUG_NAME[x], O.DRUG_NAME[y]], title=O.HAZARD_BY_ID[h]["title"]) for h, x, y in b.alerts]))
        scenarios.append(dict(id=sc["id"], title=sc["title"], blurb=sc["blurb"], age_years=sc["age_years"], drugs=sc["drugs"],
                              allergies=sc["allergies"], variants=variants))
    payload = dict(
        generated_from="store/tierzero.rl (relate-db 1.4.0) + eval/results.json",
        as_of=AS_OF, store=dict(counts=built["counts"], vault_pages=built["vault_pages"]),
        benchmark={k: bench[k] for k in ["meta", "priority1_catch", "priority1_silent_drop", "fail_closed_traps", "context_safe_popups",
                                         "all_vignettes_alert_load", "overall_exact_match", "review_time_model", "latency_band_ms"]} | dict(latency_latest_ms=latest),
        cypher=dict(roles=G.CY_ROLES, duplicate=G.CY_DUP, allergy_direct=G.CY_ALLERGY_DIRECT, allergy_cross=G.CY_ALLERGY_CROSS,
                    situation=G.CY_SITUATION, control=G.CY_CONTROL),
        scenarios=scenarios, faults=dict(stale="StaleLabCacheError", unit="UnitMismatchError", missing="MissingLabError"))
    WEB_DIR.mkdir(exist_ok=True)
    (WEB_DIR / "data.js").write_text("window.TIERZERO = " + json.dumps(payload, separators=(",", ":"), sort_keys=True) + ";\n", encoding="utf-8")
    return payload
