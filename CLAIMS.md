# CLAIMS: Evidence & Script-Output Provenance

Every metric, count and feature claim in `README.md`, `JUDGES.md`, `web/index.html`, `video/DEMO_SCRIPT_90S.md` and the Devpost submission text maps to a committed file and an offline, reproducible command below.

## 1. Deterministic Rule-Coverage & Failure-Mode Test Harness (`n = 120` curated open FDA/RxNorm/Beers vignettes; no patient data, not clinical validation)

Scope: `eval/vignettes.json` is an offline, deterministic rule-coverage and failure-mode harness on curated open-guideline vignettes (FDA labels, RxNorm classes, LOINC thresholds, AGS Beers Criteria). It checks engine fidelity and fault handling; it holds zero patient data and is not hospital or clinical validation.

Reproduce offline (zero keys, zero network):

```bash
.venv/bin/python eval/run_benchmark.py
```

| Claim | Exact Output Value | Source File & Field |
|---|---|---|
| Dataset size & non-patient disclosure | `n = 120`, `source_type = "curated_open_fda_rxnorm_beers_vignettes"`, `contains_patient_data = false` | `eval/vignettes.json` (`metadata`), `eval/results.json` (`meta`) |
| Priority-1 catch (45 gold P1 cases) | TierZero `45/45 = 100.0%` (95% CI `92.1–100.0%`) vs Flat baseline `28/45 = 62.2%` (95% CI `47.6–74.9%`) | `eval/results.json` (`priority1_catch`) |
| Priority-1 silent drops (63 gold-P1 incl. 18 traps) | TierZero `0/63 = 0.0%` (95% CI `0.0–5.8%`) vs Flat baseline `24/63 = 38.1%` (`no_alert`) vs Context-only ablation `13/63 = 20.6%` | `eval/results.json` (`priority1_silent_drop`) |
| Fail-closed lab integrity traps caught (18 traps: 6 stale, 6 unit, 6 missing) | TierZero `18/18 = 100.0%` (95% CI `82.4–100.0%`) vs Flat baseline `0/18 = 0.0%` vs Context-only ablation `13/18 = 72.2%` silent downgrades | `eval/results.json` (`fail_closed_traps`) |
| Modal pop-ups on context-safe orders (45 cases) | TierZero `0/45 = 0.0%` (95% CI `0.0–7.9%`, 40 passive notes) vs Flat baseline `33/45 = 73.3%` (`100.0%` interruptive alert reduction) | `eval/results.json` (`context_safe_popups`) |
| Exact match vs independently authored gold labels (all 120) | `120/120 = 100.0%` (95% CI `96.9–100.0%`), `mismatches = []` | `eval/results.json` (`overall_exact_match`, `mismatches`) |
| Every TierZero Priority-1 result placed in the pharmacist hold queue | `every_tierzero_p1_in_hold_queue = true`, `holds_opened = 63`, `audit_chain_valid = true` | `eval/results.json` (`priority1_silent_drop`, `audit_chain_valid`) |
| Modelled pharmacist review time saved | `36.7 min / 100 context-safe orders` (`5.8 min / 100 orders` at the benchmark mix); modelled at `30 s / avoided modal`, not a live time-motion study | `eval/results.json` (`review_time_model`) |
| End-to-end Relate Cypher evaluation latency | Deterministic band `< 5 ms` median / p95 (`latency_band_ms`). Latest verified warm run synced to `web/data.js` (`latency_latest_ms`): median `1.08 ms`, p95 `2.11 ms`, max `3.97 ms`, n = 120. Machine-dependent, so raw timing is kept out of `results.json` and written to timing.json (gitignored, created under eval/ by the benchmark run), which keeps re-runs drift-free | `eval/results.json` (`latency_band_ms`), `web/data.js` (`latency_latest_ms`) |

## 2. Relate by Neo4j Primitives & Store Counts

Reproduce offline:

```bash
.venv/bin/tierzero inspect        # read-only: opens store/tierzero.rl with read_only=True
.venv/bin/tierzero build-store    # rebuilds the store and the vault from the ontology
```

| Claim | Verified Fact | Source File |
|---|---|---|
| Embedded Relate by Neo4j runtime | `relate-db>=1.4.0` (store built on 1.4.0; tested on 1.4.0 and 1.5.0); `import relate`, `relate.connect(self.path)` | `pyproject.toml`, `src/tierzero/graph_store.py` |
| Single-file `.rl` graph store, read-only inspection | `store/tierzero.rl` (~236 KB): `69` Drugs, `57` DrugClasses, `106` `[:IS_A]` edges, `30` Hazards / HazardousSituations / Harms, `6` ControlMeasures, `4` LabTests, `24` Visits, `23` Holds, `455` total relationships; opened via `TierZeroGraphStore(..., read_only=True)` | `store/tierzero.rl`, `src/tierzero/graph_store.py`, `src/tierzero/export_web.py` |
| Human-auditable Markdown `[[wikilink]]` vault | `321` Markdown notes exported from `store/tierzero.rl` via Cypher | `store/vault/*.md`, `src/tierzero/graph_store.py` (`export_vault`) |
| Six Cypher traversal queries | `CY_ROLES` (`[:IS_A*1..4]`), `CY_DUP`, `CY_ALLERGY_DIRECT`, `CY_ALLERGY_CROSS`, `CY_SITUATION`, `CY_CONTROL` | `src/tierzero/graph_store.py` |
| Fail-closed typed exceptions | `UnitMismatchError`, `StaleLabCacheError`, `MissingLabError`, `OverrideGateError` | `src/tierzero/exceptions.py`, `src/tierzero/engine.py` |
| Append-only SHA-256 hash-chained HITL audit trail & Undo | `audit_hash()`, `HoldQueue.submit_decision()`, `HoldQueue.undo_decision()`, `verify_audit_chain()` | `src/tierzero/graph_store.py`, `src/tierzero/engine.py` |
| Workflow diagram | Order → Relate traversal → lab gate → ISO 14971 tier → passive note or pharmacist hold | `docs/workflow.svg` |

## 3. CLI, Offline Test Suite & Browser Demo

Reproduce offline:

```bash
.venv/bin/pytest -v
.venv/bin/tierzero check --drugs lisinopril spironolactone --k 4.1 --egfr 78
```

| Claim | Verified Fact | Source File |
|---|---|---|
| Offline pytest suite | `33 passed` across 5 test files (`test_graph_store.py`, `test_safety_engine.py`, `test_fail_closed_traps.py`, `test_hitl_audit.py`, `test_benchmark_and_web.py`) | `tests/` |
| CLI commands | `build-store`, `evaluate`, `benchmark`, `export-web`, `inspect` (read-only inspection of `store/tierzero.rl`), `check` (ad-hoc prescription check from drug names and lab values) | `src/tierzero/cli.py`, `pyproject.toml` |
| Zero-install, logged-out browser demo | Root `index.html` redirects to `web/index.html`; self-contained page + `web/data.js` (6 ward scenarios × 4 fault variants exported from `store/tierzero.rl`), SVG graph explorer, "Break My Ward" fault injector, HITL override gate with pure-JS SHA-256 chain | `index.html`, `web/index.html`, `web/data.js`, `src/tierzero/export_web.py` |

## 4. Literature & Author Claims

| Claim | Verified Source |
|---|---|
| Over 90% of CDSS DDI alerts are overridden | `PMID:38899788` (*Health Informatics Journal*, 2024, doi [10.1177/14604582241263242](https://doi.org/10.1177/14604582241263242)); `PMID:38641410` (*JAMIA*, 2024, doi [10.1093/jamia/ocae076](https://doi.org/10.1093/jamia/ocae076)) |
| Author credentials (Devpost submission text only) | Dr. Ahmed Zayed — MB BCh, Alexandria University (Oct 2010); M.Sc. candidate in Applied Health Informatics and Digital Medicine, RWTH Aachen (Oct 2026–summer 2028); GitHub `@DrAhmed7887` |

## 5. Demo video script

Every spoken number in [`video/DEMO_SCRIPT_90S.md`](video/DEMO_SCRIPT_90S.md) maps to `eval/results.json` in its Claim-to-Script Verification Table.
