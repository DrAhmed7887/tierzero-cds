"""tierzero CLI: build-store | evaluate | benchmark | export-web | inspect | check"""
from __future__ import annotations

import argparse
import json
import sys

from . import RL_PATH

SAMPLE_DRUGS = ("lisinopril", "spironolactone")
CY_SAMPLE_IS_A = (
    "MATCH p = (d:Drug {generic_name:$name})-[:IS_A*1..4]->(c:DrugClass) "
    "RETURN c.concept_id AS class_id, c.label AS label, length(p) AS hops, [n IN nodes(p) | n.nid] AS path "
    "ORDER BY hops, class_id"
)


def _jsonable(v):
    """Relate Node / Relationship / Path values expose to_dict(); everything else passes through."""
    if hasattr(v, "to_dict"):
        return _jsonable(v.to_dict())
    if isinstance(v, dict):
        return {str(k): _jsonable(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_jsonable(x) for x in v]
    if v is None or isinstance(v, (str, int, float, bool)):
        return v
    return str(v)


# ---------------------------------------------------------------------------------------- inspect
def _cmd_inspect(a) -> int:
    from .graph_store import TierZeroGraphStore
    try:
        store = TierZeroGraphStore(a.store, read_only=True)
    except FileNotFoundError as e:
        print(f"error: {e}. Build it with `tierzero build-store`.", file=sys.stderr)
        return 2
    except Exception as e:  # corrupt / unreadable file
        print(f"error: could not open Relate store {a.store}: {type(e).__name__}: {e}", file=sys.stderr)
        return 2
    with store:
        out = dict(store=str(a.store), read_only=True, counts=store.counts(),
                   is_a_traversals={d: store.q(CY_SAMPLE_IS_A, {"name": d}) for d in SAMPLE_DRUGS},
                   audit_chain_valid=store.verify_audit_chain(), audit_entries=len(store.audit_entries()))
        if a.cypher:
            try:
                rows = store.q(a.cypher)
            except Exception as e:
                print(f"error: Cypher query failed (store is opened read_only=True): {type(e).__name__}: {e}", file=sys.stderr)
                return 1
            out["cypher"] = dict(query=a.cypher, n_rows=len(rows), rows=_jsonable(rows))
    if a.json:
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return 0
    c = out["counts"]
    print(f"Relate store: {out['store']} (opened read_only=True; file bytes untouched)")
    print("Nodes:  " + " · ".join(f"{k}={v}" for k, v in c.items() if k not in ("IS_A", "relationships")))
    print(f"Edges:  IS_A={c['IS_A']} · relationships={c['relationships']}")
    for d, rows in out["is_a_traversals"].items():
        print(f"[:IS_A*1..4] from {d}:")
        for r in rows:
            print(f"  {r['hops']} hop(s)  {r['class_id']:<16s} {r['label']:<38s} {' -> '.join(r['path'])}")
    print(f"Audit chain valid: {out['audit_chain_valid']} ({out['audit_entries']} OverrideDecision entries)")
    if "cypher" in out:
        print(f"Cypher: {a.cypher}\n{out['cypher']['n_rows']} row(s)")
        for r in out["cypher"]["rows"]:
            print("  " + json.dumps(r, ensure_ascii=False))
    return 0


# ---------------------------------------------------------------------------------------- check
def _cmd_check(a) -> int:
    from . import AS_OF
    from . import ontology as O
    from .engine import HoldQueue, TierZeroEngine
    from .graph_store import TierZeroGraphStore
    from .scenarios import build_context

    drugs, unknown = [], []
    for d in a.drugs:
        name = d.strip().lower()
        (drugs if name in O.DRUG_BY_NAME else unknown).append(name)
    if unknown:
        print(f"error: unknown drug(s): {', '.join(unknown)}\nvalid drugs: {', '.join(sorted(O.DRUG_BY_NAME))}", file=sys.stderr)
        return 2
    allergies = []
    for raw in a.allergy or []:
        cls, _, sev = raw.partition(":")
        cls, sev = cls.strip().upper(), (sev.strip().lower() or "severe")
        if cls not in O.CLASSES:
            print(f"error: unknown allergy class '{cls}'\nvalid classes: {', '.join(sorted(O.CLASSES))}", file=sys.stderr)
            return 2
        if sev not in ("severe", "mild"):
            print(f"error: allergy severity must be 'severe' or 'mild', got '{sev}'", file=sys.stderr)
            return 2
        allergies.append(dict(class_id=cls, severity=sev))
    labs = []
    for loinc, value, unit in ((O.K, a.k, a.k_unit), (O.EGFR, a.egfr, a.egfr_unit), (O.INR, a.inr, "ratio"), (O.QTC, a.qtc, "ms")):
        if value is not None:
            labs.append(dict(loinc=loinc, value=value, unit=unit, age_hours=a.lab_age))
    spec = dict(drugs=drugs, labs=labs, allergies=allergies, age_years=a.age)

    with TierZeroGraphStore(":memory:") as st:
        st.record_encounter(build_context("cli-check", spec, AS_OF))
        res = TierZeroEngine(st).evaluate("cli-check", hold_queue=HoldQueue(st, clock=lambda: AS_OF))
    if a.json:
        print(json.dumps(res.to_dict(), indent=1, ensure_ascii=False))
        return 0
    lab_txt = ", ".join(f"{O.LABS[l['loinc']]['analyte']} {l['value']} {l['unit']} ({l['age_hours']} h old)" for l in labs) or "none"
    print(f"Orders: {' + '.join(drugs)} | age {a.age} | labs: {lab_txt} | allergies: "
          f"{', '.join(x['class_id'] + ':' + x['severity'] for x in allergies) or 'none'}")
    print(f"Final priority: {res.final_priority} | hold_id: {res.hold_id or '-'} | {res.latency_ms:.1f} ms")
    if not res.assessments:
        print("  No hazard path matched in the Relate graph (NO_ALERT).")
    for x in res.assessments:
        print(f"\n  {x.hazard_id} [{x.priority}] {x.title}")
        print(f"    control tier: {x.control_tier}{'  fault: ' + x.fault if x.fault else ''}")
        print(f"    ISO 14971 risk: S({x.severity}) x P({x.iso_p1} x {x.iso_p2} = {x.iso_p}) = {x.iso_risk} | SFMEA RPN: {x.rpn}")
        print(f"    rationale: {x.rationale}")
        print(f"    cypher: {x.cypher}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="tierzero", description="TierZero CDS on Relate by Neo4j")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build-store", help="build store/tierzero.rl and the Markdown vault")
    ev = sub.add_parser("evaluate", help="evaluate a ward scenario (s1..s6) or benchmark vignette (V001..V120)")
    ev.add_argument("case")
    ev.add_argument("--fault", choices=["clean", "stale", "unit", "missing"], default="clean")
    ev.add_argument("--json", action="store_true")
    bm = sub.add_parser("benchmark", help="run the 120-vignette benchmark and write eval/results.json (+ gitignored eval/timing.json)")
    bm.add_argument("--update-web", action="store_true", help="also rebuild web/data.js")
    bm.add_argument("--no-write", action="store_true")
    sub.add_parser("export-web", help="rebuild the store and write web/data.js from real Relate output")
    ins = sub.add_parser("inspect", help="open the committed .rl store read-only: counts, IS_A traversals, audit chain, ad-hoc Cypher")
    ins.add_argument("--store", default=str(RL_PATH), help="path to a Relate .rl file (default: store/tierzero.rl)")
    ins.add_argument("--cypher", help="read-only Cypher query to run against the store")
    ins.add_argument("--json", action="store_true")
    ck = sub.add_parser("check", help="evaluate an ad-hoc order set in an in-memory Relate store")
    ck.add_argument("--drugs", nargs="+", required=True, metavar="DRUG", help="generic drug names (e.g. lisinopril spironolactone)")
    ck.add_argument("--k", type=float, help="serum potassium value")
    ck.add_argument("--k-unit", default="mmol/L")
    ck.add_argument("--egfr", type=float, help="eGFR value")
    ck.add_argument("--egfr-unit", default="mL/min/1.73m2")
    ck.add_argument("--inr", type=float, help="INR (unit: ratio)")
    ck.add_argument("--qtc", type=float, help="QTc interval (unit: ms)")
    ck.add_argument("--lab-age", type=float, default=2.0, help="age of every supplied lab in hours (default 2.0; >24 is stale)")
    ck.add_argument("--age", type=int, default=65, help="patient age in years (default 65)")
    ck.add_argument("--allergy", nargs="+", metavar="CLASS[:SEVERITY]", help="e.g. CLS_PENICILLINS:severe (severity defaults to severe)")
    ck.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    if a.cmd == "build-store":
        from .export_web import build_store
        b = build_store()
        print("store/tierzero.rl built:", json.dumps(b["counts"]), f"| vault pages: {b['vault_pages']}")
    elif a.cmd == "benchmark":
        from .benchmark import run_with_timing, summary
        r, timing = run_with_timing(write=not a.no_write)
        if a.update_web:
            from .export_web import export_web
            export_web(timing=timing)
        print(summary(r, timing=timing))
        return 0 if not r["mismatches"] else 1
    elif a.cmd == "export-web":
        from .export_web import export_web
        p = export_web()
        print(f"web/data.js written: {len(p['scenarios'])} scenarios x 4 variants; store {p['store']['counts']['relationships']} relationships")
    elif a.cmd == "inspect":
        return _cmd_inspect(a)
    elif a.cmd == "check":
        return _cmd_check(a)
    elif a.cmd == "evaluate":
        from .engine import TierZeroEngine
        from .graph_store import TierZeroGraphStore
        from .scenarios import SCENARIOS, build_context, inject_fault
        from . import EVAL_DIR
        spec = next((s for s in SCENARIOS if s["id"] == a.case), None)
        if spec is None:
            spec = next((v for v in json.loads((EVAL_DIR / "vignettes.json").read_text())["vignettes"] if v["id"] == a.case), None)
        if spec is None:
            print(f"unknown case {a.case}", file=sys.stderr)
            return 2
        spec, _ = inject_fault(spec, a.fault)
        with TierZeroGraphStore(":memory:") as st:
            st.record_encounter(build_context("cli", spec))
            r = TierZeroEngine(st).evaluate("cli")
        if a.json:
            print(json.dumps(r.to_dict(), indent=1))
        else:
            print(f"{a.case} [{a.fault}] -> {r.final_priority} ({r.latency_ms:.1f} ms)")
            for x in r.assessments:
                print(f"  {x.priority:26s} {x.control_tier:30s} {x.hazard_id:24s} risk={x.iso_risk} rpn={x.rpn} {x.fault or ''}\n    {x.rationale}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
