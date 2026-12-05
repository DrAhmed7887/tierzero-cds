# TierZero CDS

**Graph-governed medication safety that stops alert fatigue without dropping a single critical alert, running on an embedded Relate by Neo4j graph.**

![TierZero CDS Workflow](docs/workflow.svg)

> **Buyer & stake:** An on-call clinical pharmacist loses a modelled **36.7 min per 100 context-safe orders** clearing repetitive pop-ups (over 90% of CDSS alerts are overridden, `PMID:38899788`) while risking a missed life-threatening contraindication.
> **Test-harness verdict (`n = 120` curated open FDA/RxNorm/Beers vignettes — no patient data, not clinical validation):** **0/63 Priority-1 silent drops** and **0/45 context-safe modal pop-ups**, vs **24/63** missed Priority-1 alerts and **33/45** context-safe pop-ups on a flat pairwise baseline. Per-order-set Cypher evaluation stays in the **< 5 ms** band (latest verified warm run: **1.08 ms** median / **2.11 ms** p95, max 3.97 ms, n = 120).

## Try it in 30 seconds (zero install, no login)

Open [`index.html`](index.html) (redirects to [`web/index.html`](web/index.html)) in any browser. No server, no API keys.

1. **S1 (context-safe downgrade):** fresh `K+ 4.1 mmol/L` and `eGFR 78` turn a flat pairwise pop-up into a passive chart note.
2. **Break My Ward → Inject Stale Lab (31h > 24h)** or **Inject Unit Mismatch (mg/dL)**: TierZero fails closed (`StaleLabCacheError` / `UnitMismatchError`) instead of guessing.
3. **Attempt Unauthorized Override (Blank Rationale)**: the pharmacist gate blocks the order; sign a rationale (≥ 12 chars), approve, then **Undo Last Decision** and watch the SHA-256 hash-chained audit trail.

## Use case

CDSS medication alerts are overridden more than 90% of the time (`PMID:38899788`), so clinicians learn to click through them, and the rare lethal alert gets lost in the noise. TierZero decides each alert from connected context rather than from a flat drug-pair table:

- **Class cascades:** `Drug -[:IS_A*1..4]-> DrugClass <-[:TRIGGERS]- Hazard` finds drug-drug, triple-whammy, renal-dose and duplicate-therapy hazards across the class hierarchy, not just exact pairs.
- **Risk chain:** `Hazard -[:LEADS_TO]-> HazardousSituation -[:CAUSES]-> Harm` and `HazardousSituation -[:MITIGATED_BY]-> ControlMeasure` give an ISO 14971 risk and the control tier.
- **Lab context:** `HazardousSituation -[:REQUIRES_LAB]-> LabTest`, checked against the visit's `Visit -[:HAS_LAB]-> LabObservation` (LOINC, unit, timestamp). Fresh, in-range labs downgrade a pop-up to a passive note; stale, wrong-unit or missing labs fail closed.
- **Allergies:** `Visit -[:HAS_ALLERGY]-> Allergy -[:TO_CLASS]-> DrugClass -[:CROSS_REACTS]-> DrugClass`.
- **Human in the loop:** `Visit -[:HELD_AS]-> Hold -[:DECIDED]-> OverrideDecision`, an append-only, hash-chained decision log with undo.

## How it uses Relate

- **Mode:** single file — [`store/tierzero.rl`](store/tierzero.rl), opened with `read_only=True` for inspection; `:memory:` for isolated CLI and test runs.
- **Why this mode:** zero external server and zero network calls; in-process Cypher in < 5 ms via `relate-db>=1.4.0` (store built on 1.4.0, tested on 1.4.0 and 1.5.0); one committed `.rl` file judges can open directly, plus a Cypher-exported Markdown `[[wikilink]]` vault in [`store/vault/`](store/vault/).
- **What the graph models:** node labels `Patient`, `Visit`, `Drug`, `DrugClass`, `LabTest`, `LabObservation`, `Allergy`, `Hazard`, `HazardousSituation`, `Harm`, `ControlMeasure`, `Hold`, `OverrideDecision`; relationships `HAS_VISIT`, `ORDERED`, `IS_A`, `HAS_LAB`, `HAS_ALLERGY`, `TO_CLASS`, `CROSS_REACTS`, `TRIGGERS`, `LEADS_TO`, `CAUSES`, `REQUIRES_LAB`, `MITIGATED_BY`, `HELD_AS`, `DECIDED`. Fail-closed lab integrity sits on the `REQUIRES_LAB` edges; the HITL `HoldQueue` writes `Hold` and `OverrideDecision` nodes into the same store.

Six Cypher traversals live in [`src/tierzero/graph_store.py`](src/tierzero/graph_store.py): `CY_ROLES` (multi-hop `[:IS_A*1..4]` class cascades), `CY_DUP` (duplicate therapy), `CY_ALLERGY_DIRECT`, `CY_ALLERGY_CROSS`, `CY_SITUATION` and `CY_CONTROL` (ISO 14971 `P = P1 × P2`, `Risk = Severity × P`; SFMEA `RPN = S × O × D`).

## Setup and run

Offline, no API keys (Python 3.10+; tested on 3.12):

```bash
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -e ".[dev]"
.venv/bin/python eval/run_benchmark.py && .venv/bin/pytest -v     # 120-case harness + 33 tests
.venv/bin/tierzero inspect                                          # read-only look inside store/tierzero.rl
.venv/bin/tierzero check --drugs lisinopril spironolactone --k 4.1 --egfr 78
```

Other CLI commands: `tierzero build-store`, `tierzero evaluate s1 --fault stale`, `tierzero benchmark --update-web`, `tierzero export-web`.

`eval/results.json` is byte-for-byte deterministic: it stores only the `< 5 ms` latency band, so re-runs leave zero git diff. Wall-clock timing goes to a gitignored `timing.json` under `eval/`.

## Where the data lives

| Path | What it is |
|---|---|
| [`store/tierzero.rl`](store/tierzero.rl) | Single-file Relate store (~236 KB): 69 drugs, 57 classes, 106 `[:IS_A]` edges, 30 hazards / situations / harms, 6 control measures, 4 lab tests, 24 visits, 23 holds, 455 relationships |
| [`store/vault/`](store/vault/) | 321 Markdown notes with `[[wikilinks]]`, exported from the store by Cypher |
| [`eval/vignettes.json`](eval/vignettes.json) | 120 curated open-guideline vignettes with independently authored gold labels (no patient data) |
| [`eval/results.json`](eval/results.json) | Deterministic harness results |

## Benchmark results (`eval/results.json`)

| Metric (`n = 120`; no patient data, not clinical validation) | TierZero (Relate) | Flat pairwise baseline |
|---|---|---|
| Priority-1 catch (45 gold P1 cases) | **45/45 (100.0%, CI 92.1–100%)** | 28/45 (62.2%) |
| Priority-1 silent drops (63 gold P1 incl. 18 traps) | **0/63 (0.0%, CI 0.0–5.8%)** | 24/63 (38.1%) |
| Fail-closed lab traps caught (6 stale, 6 unit, 6 missing) | **18/18 (100.0%, CI 82.4–100%)** | 0/18 (0.0%) |
| Modal pop-ups on context-safe orders (45 cases) | **0/45 (0.0%, CI 0.0–7.9%)**, 40 passive notes | 33/45 (73.3%) |
| Context-safe interruptive alert reduction | **100.0%** | — |
| Modelled review time saved / 100 context-safe orders | **36.7 min** (30 s per modal, modelled) | — |

Ablation: switching off the lab-integrity gates (context-only) lets **13/63 (20.6%)** Priority-1 cases drop silently.

## Repository layout

- `src/tierzero/` — Relate graph store, deterministic engine, HITL `HoldQueue`, flat baseline, CLI, web exporter.
- `store/` — committed `tierzero.rl` and the 321-note vault.
- `eval/` — vignettes, offline runner (`run_benchmark.py`), `results.json`.
- `web/` — zero-install browser demo (`index.html` + `data.js` exported from `store/tierzero.rl`).
- `tests/` — 33 offline pytest tests across 5 files: `.rl` persistence, Cypher traversals, all 4 safety domains, fail-closed traps, HITL audit integrity.
- `docs/workflow.svg` — workflow diagram.
- [`JUDGES.md`](JUDGES.md) (rubric map), [`CLAIMS.md`](CLAIMS.md) (claim-to-file provenance), [`SPEC.md`](SPEC.md) (design), [`video/DEMO_SCRIPT_90S.md`](video/DEMO_SCRIPT_90S.md) (demo script).

## Evidence anchors

- DDI alert override meta-analysis (*Health Informatics Journal*, 2024): [10.1177/14604582241263242](https://doi.org/10.1177/14604582241263242) (`PMID:38899788`)
- AI optimisation of CDSS medication alerts (*JAMIA*, 2024): [10.1093/jamia/ocae076](https://doi.org/10.1093/jamia/ocae076) (`PMID:38641410`)

## Limits

- Curated test vignettes only (`eval/vignettes.json`), aligned to open FDA labels, RxNorm classes, LOINC thresholds and the AGS Beers Criteria; zero live hospital or patient-identifying data.
- Research and educational prototype; not cleared as a medical device under EU MDR or FDA rules.
- The harness checks rule coverage and failure handling against independently authored gold labels — not clinical validation, retrospective EHR evaluation or prospective outcomes.
- ISO 14971 `P1`/`P2` weights, SFMEA scores and the 30 s/modal time saving are illustrative modelled parameters, not epidemiological or time-motion measurements.
- Covers 69 drugs, 57 classes and 30 high-severity hazards across DDI, renal, allergy and duplicate therapy, not a full drug compendium.

License: Apache-2.0 ([`LICENSE`](LICENSE)).
