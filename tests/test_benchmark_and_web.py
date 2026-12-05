"""End-to-end offline tests for the 120-vignette benchmark, CLI, and zero-install web demo assets."""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess

from tierzero import EVAL_DIR, RL_PATH, ROOT, WEB_DIR
from tierzero.benchmark import run as run_benchmark
from tierzero.cli import main as cli_main
from tierzero.graph_store import GENESIS, audit_hash


def test_curated_vignettes_corpus_has_120_cases_and_no_patient_data():
    payload = json.loads((EVAL_DIR / "vignettes.json").read_text(encoding="utf-8"))
    meta = payload["metadata"]
    assert meta["contains_patient_data"] is False
    assert meta["source_type"] == "curated_open_fda_rxnorm_beers_vignettes"
    assert meta["n"] == 120
    vignettes = payload["vignettes"]
    assert len(vignettes) == 120
    ids = [v["id"] for v in vignettes]
    assert len(set(ids)) == 120


def test_offline_benchmark_achieves_zero_silent_drops_and_zero_context_safe_popups():
    res = run_benchmark(write=False)
    assert res["meta"]["n"] == 120
    assert res["mismatches"] == []
    assert res["overall_exact_match"]["k"] == 120
    assert res["priority1_catch"]["tierzero"]["k"] == 45
    assert res["priority1_silent_drop"]["tierzero"]["k"] == 0
    assert res["priority1_silent_drop"]["every_tierzero_p1_in_hold_queue"] is True
    assert res["fail_closed_traps"]["tierzero"]["k"] == 18
    assert res["fail_closed_traps"]["flat_baseline"]["k"] == 0
    assert res["context_safe_popups"]["tierzero"]["k"] == 0
    assert res["context_safe_popups"]["flat_baseline"]["k"] == 33
    assert res["context_safe_popups"]["interruptive_alert_reduction_pct"] == 100.0
    assert res["audit_chain_valid"] is True


def test_committed_results_json_matches_live_benchmark_field_for_field():
    committed = json.loads((EVAL_DIR / "results.json").read_text(encoding="utf-8"))
    live = run_benchmark(write=False)
    assert "latency_ms" not in committed  # ephemeral wall-clock lives in gitignored eval/timing.json
    assert committed["latency_band_ms"]["band_label"] == "< 5 ms"
    assert live == committed
    assert json.dumps(live, indent=1) + "\n" == (EVAL_DIR / "results.json").read_text(encoding="utf-8")


def test_cli_evaluate_runs_cleanly_for_clean_and_fault_modes(capsys):
    rc_clean = cli_main(["evaluate", "s1", "--json"])
    assert rc_clean == 0
    out_clean = json.loads(capsys.readouterr().out)
    assert out_clean["final_priority"] == "DOWNGRADED_PASSIVE_NOTE"

    rc_stale = cli_main(["evaluate", "s1", "--fault", "stale", "--json"])
    assert rc_stale == 0
    out_stale = json.loads(capsys.readouterr().out)
    assert out_stale["final_priority"] == "PRIORITY_1_HARD_STOP"
    assert out_stale["assessments"][0]["fault"] == "STALE_LAB"

    # inspect: opens the committed .rl read-only and must leave its bytes untouched
    sha_before = hashlib.sha256(RL_PATH.read_bytes()).hexdigest()
    assert cli_main(["inspect", "--json"]) == 0
    out_inspect = json.loads(capsys.readouterr().out)
    assert out_inspect["read_only"] is True
    assert out_inspect["counts"]["Drug"] == 69 and out_inspect["counts"]["Visit"] == 24
    assert out_inspect["counts"]["IS_A"] == 106 and out_inspect["counts"]["relationships"] == 455
    assert {"CLS_ACEI", "CLS_RAAS"} <= {r["class_id"] for r in out_inspect["is_a_traversals"]["lisinopril"]}
    assert {"CLS_MRA", "CLS_KSPARING"} <= {r["class_id"] for r in out_inspect["is_a_traversals"]["spironolactone"]}
    assert out_inspect["audit_chain_valid"] is True
    assert cli_main(["inspect", "--json", "--cypher", "MATCH (h:Hazard) RETURN count(h) AS n"]) == 0
    assert json.loads(capsys.readouterr().out)["cypher"]["rows"] == [{"n": 30}]
    assert cli_main(["inspect", "--cypher", "CREATE (:ShouldNotPersist)"]) == 1  # write rejected on read-only store
    assert cli_main(["inspect", "--store", str(RL_PATH.parent / "does-not-exist.rl")]) == 2
    capsys.readouterr()
    assert hashlib.sha256(RL_PATH.read_bytes()).hexdigest() == sha_before
    assert not (RL_PATH.parent / "does-not-exist.rl").exists()

    # check: ad-hoc order set in an in-memory Relate store
    base = ["check", "--drugs", "lisinopril", "spironolactone", "--k", "4.1", "--egfr", "78", "--json"]
    assert cli_main(base) == 0
    out_check = json.loads(capsys.readouterr().out)
    assert out_check["final_priority"] == "DOWNGRADED_PASSIVE_NOTE" and out_check["hold_id"] is None
    assert cli_main(base + ["--lab-age", "31"]) == 0
    out_check_stale = json.loads(capsys.readouterr().out)
    assert out_check_stale["final_priority"] == "PRIORITY_1_HARD_STOP"
    assert out_check_stale["assessments"][0]["fault"] == "STALE_LAB"
    assert out_check_stale["hold_id"] == "HOLD-cli-check"
    assert cli_main(["check", "--drugs", "Amoxicillin", "--allergy", "CLS_PENICILLINS", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["final_priority"] == "PRIORITY_1_HARD_STOP"
    assert cli_main(["check", "--drugs", "lisinopril", "notadrug"]) == 2
    err = capsys.readouterr().err
    assert "unknown drug" in err and "notadrug" in err and "spironolactone" in err
    assert cli_main(["check", "--drugs", "amoxicillin", "--allergy", "CLS_NOPE:severe"]) == 2
    capsys.readouterr()


def test_web_demo_assets_exist_and_contain_valid_relate_payload(tmp_path):
    html_path = WEB_DIR / "index.html"
    data_path = WEB_DIR / "data.js"
    assert html_path.exists()
    assert data_path.exists()

    html = html_path.read_text(encoding="utf-8")
    assert 'src="data.js"' in html
    assert "Break My Ward" in html
    assert "Attempt Unauthorized Override" in html
    assert "PMID:38899788" in html

    raw_js = data_path.read_text(encoding="utf-8").strip()
    assert raw_js.startswith("window.TIERZERO = ") and raw_js.endswith(";")
    payload = json.loads(raw_js[len("window.TIERZERO = ") : -1])
    assert len(payload["scenarios"]) == 6
    assert payload["benchmark"]["meta"]["n"] == 120
    assert payload["benchmark"]["priority1_silent_drop"]["tierzero"]["k"] == 0

    # GitHub Pages entry point at repo root redirects to the demo
    root_index = ROOT / "index.html"
    assert root_index.exists()
    root_html = root_index.read_text(encoding="utf-8")
    assert 'url=web/index.html' in root_html and 'href="web/index.html"' in root_html
    assert 'window.location.replace("web/index.html"' in root_html

    # Browser SHA-256 must hash UTF-8 bytes, matching graph_store.audit_hash byte-for-byte
    m = re.search(r"function sha256\(str\) \{.*?\n      \}\n", html, re.S)
    assert m, "function sha256(str) not found in web/index.html"
    js_sha = m.group(0)
    assert "new TextEncoder().encode(" in js_sha and "charCodeAt" not in js_sha
    fields = (0, "DECISION", "HOLD-s2-clean", "RPh-402", "APPROVE_OVERRIDE", "K+ ≥ 5.6 mmol/L — Dr. José, µmol/L",
              "2026-12-01T12:00:00+00:00", -1, GENESIS)
    raw = "|".join(str(x) for x in fields)
    if shutil.which("node"):
        script = tmp_path / "sha_parity.js"
        script.write_text(js_sha + f"\nprocess.stdout.write(sha256({json.dumps(raw, ensure_ascii=False)}));\n", encoding="utf-8")
        js_hex = subprocess.run(["node", str(script)], capture_output=True, text=True, check=True, timeout=30).stdout.strip()
        assert js_hex == audit_hash(*fields) == hashlib.sha256(raw.encode("utf-8")).hexdigest()


def test_web_data_deterministic_fields_match_results_and_latency_fields_valid():
    committed = json.loads((EVAL_DIR / "results.json").read_text(encoding="utf-8"))
    raw_js = (WEB_DIR / "data.js").read_text(encoding="utf-8").strip()
    bench = json.loads(raw_js[len("window.TIERZERO = ") : -1])["benchmark"]
    for key in ["meta", "priority1_catch", "priority1_silent_drop", "fail_closed_traps", "context_safe_popups",
                "all_vignettes_alert_load", "overall_exact_match", "review_time_model", "latency_band_ms"]:
        assert bench[key] == committed[key], key
    band = bench["latency_band_ms"]
    assert band["median_upper_bound_ms"] == 5.0 and band["p95_upper_bound_ms"] == 5.0 and band["band_label"] == "< 5 ms"
    assert "latency_latest_ms" in bench
    latest = bench["latency_latest_ms"]
    if latest is not None:  # wall-clock values are machine-dependent: validate shape only
        assert latest["median_ms"] > 0 and latest["p95_ms"] >= latest["median_ms"] and latest["n"] == 120


def test_gitignore_excludes_ephemeral_timing():
    from tierzero import EVAL_DIR as E
    assert "eval/timing.json" in (E.parent / ".gitignore").read_text().splitlines()
