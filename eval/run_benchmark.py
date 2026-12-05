#!/usr/bin/env python3
"""Run the full offline benchmark: python3 eval/run_benchmark.py [--update-web] [--no-write]

Writes deterministic eval/results.json and gitignored eval/timing.json (wall-clock).
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from tierzero.benchmark import run_with_timing, summary  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--update-web", action="store_true", help="also rebuild the store and web/data.js (incl. latest warm-run latency)")
    ap.add_argument("--no-write", action="store_true", help="do not write eval/results.json or eval/timing.json")
    a = ap.parse_args()
    res, timing = run_with_timing(write=not a.no_write)
    if a.update_web:
        from tierzero.export_web import export_web
        export_web(timing=timing)
        print("web/data.js updated")
    print(summary(res, timing=timing))
    sys.exit(0 if not res["mismatches"] else 1)
