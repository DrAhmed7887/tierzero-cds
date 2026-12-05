# SPEC: TierZero CDS (Relate by Neo4j Hackathon)

**Event:** Relate by Neo4j Hackathon (https://relate.devpost.com/)
**License:** Apache-2.0 (`LICENSE`)
**Principle:** code decides, the graph explains. Every decision is deterministic and traceable to a Cypher path.

## 1. Buyer and outcome

- **Buyer:** a hospital medication-safety pharmacist and ward physician who override more than 90% of repetitive CDSS alerts (`PMID:38899788`) and risk missing the rare lethal one.
- **Outcome:** zero silent drops on Priority-1 hazardous situations while turning context-safe pop-ups into passive chart notes, measured against a flat pairwise drug-interaction baseline (`src/tierzero/baseline.py`).
- **Human in the loop:** every Priority-1 hard stop holds order finalization in a pharmacist queue with an append-only, hash-chained decision log and undo.

## 2. Storage: embedded Relate, single file

- Runtime: `relate-db>=1.4.0` (store built on 1.4.0, tested on 1.4.0 and 1.5.0), in-process via `relate.connect(path)` in `src/tierzero/graph_store.py`. No server, no network.
- Persistent store: `store/tierzero.rl` (~236 KB; 69 drugs, 57 classes, 106 `[:IS_A]` edges, 30 hazards / situations / harms, 6 control measures, 4 lab tests, 24 visits, 23 holds, 455 relationships). Inspection opens it with `TierZeroGraphStore(path, read_only=True)`; CLI evaluation and tests use `:memory:` stores.
- Markdown mirror: `export_vault` writes 321 `[[wikilink]]` notes to `store/vault/` from Cypher queries over the store.

## 3. Graph schema

- **Nodes:** `Patient`, `Visit`, `Drug` (`rxnorm_id`, `generic_name`), `DrugClass` (`concept_id`, `label`), `LabTest` (`loinc_code`, `unit`), `LabObservation` (`loinc_code`, `value`, `unit`, `measured_at`), `Allergy` (`severity`, `reaction`), `Hazard` (`hazard_id`, `domain`, `mode`), `HazardousSituation` (`severity`, `p1_prob`, `p2_prob`, S/O/D), `Harm` (`outcome`, `severity_score`), `ControlMeasure` (`tier`, `action_type`, `enforces_hold`), `Hold`, `OverrideDecision` (`seq`, `kind`, `hash`, `prev_hash`).
- **Relationships:** `(Patient)-[:HAS_VISIT]->(Visit)`, `(Visit)-[:ORDERED]->(Drug)`, `(Drug|DrugClass)-[:IS_A]->(DrugClass)`, `(Visit)-[:HAS_LAB]->(LabObservation)`, `(Visit)-[:HAS_ALLERGY]->(Allergy)-[:TO_CLASS]->(DrugClass)`, `(DrugClass)-[:CROSS_REACTS]->(DrugClass)`, `(Hazard)-[:TRIGGERS {role}]->(DrugClass)`, `(Hazard)-[:LEADS_TO]->(HazardousSituation)-[:CAUSES]->(Harm)`, `(HazardousSituation)-[:REQUIRES_LAB]->(LabTest)`, `(HazardousSituation)-[:MITIGATED_BY]->(ControlMeasure)`, `(Visit)-[:HELD_AS]->(Hold)-[:DECIDED]->(OverrideDecision)`.

## 4. Cypher traversals (`src/tierzero/graph_store.py`)

| Query | Purpose |
|---|---|
| `CY_ROLES` | `(Visit)-[:ORDERED]->(Drug)-[:IS_A*1..4]->(DrugClass)<-[:TRIGGERS]-(Hazard)`: drug-drug, triple-whammy and renal-dose class cascades |
| `CY_DUP` | two ordered drugs reaching the same duplicate-therapy class |
| `CY_ALLERGY_DIRECT` | ordered drug inside a documented allergy class |
| `CY_ALLERGY_CROSS` | ordered drug inside a class that `CROSS_REACTS` with the allergy class |
| `CY_SITUATION` | `Hazard -> HazardousSituation -> Harm` with risk parameters |
| `CY_CONTROL` | `HazardousSituation -[:MITIGATED_BY]-> ControlMeasure` for the computed tier |

## 5. Deterministic decision (`src/tierzero/engine.py`)

- **ISO 14971:** `P = P1 × P2`, `Risk = Severity × P`; **SFMEA:** `RPN = S × O × D`. Risk, lab context and allergy severity set the priority (`PRIORITY_1_HARD_STOP`, `PRIORITY_2_ADVISORY`, `DOWNGRADED_PASSIVE_NOTE`, `NO_ALERT`) and the control tier selects the `ControlMeasure`.
- **Fail-closed lab gates:** labs required by a hazard (`REQUIRES_LAB`) are validated against the visit's `LabObservation` by LOINC code. Wrong unit raises `UnitMismatchError`, older than 24 h raises `StaleLabCacheError`, absent raises `MissingLabError`; each forces a Priority-1 hold, never a guessed value.
- **HITL `HoldQueue`:** opens `Hold` nodes; `submit_decision` and `undo_decision` append `OverrideDecision` nodes chained by SHA-256 (`audit_hash`, `verify_audit_chain`). A blank or short rationale (< 12 chars) raises `OverrideGateError`.

## 6. Interfaces

- **Browser demo (zero install):** root `index.html` redirects to `web/index.html`, which reads `web/data.js` (6 ward scenarios × 4 fault variants exported from real Relate output by `src/tierzero/export_web.py`). Includes the SVG graph explorer, "Break My Ward" fault injector and the override gate.
- **CLI (`tierzero`, `src/tierzero/cli.py`):** `build-store`, `evaluate <case> [--fault]`, `benchmark [--update-web]`, `export-web`, `inspect` (read-only store inspection), `check --drugs ... --k ... --egfr ...` (ad-hoc prescription check).

## 7. Test harness

- `eval/vignettes.json`: `n = 120` curated open-guideline vignettes (FDA labels, RxNorm classes, LOINC thresholds, AGS Beers Criteria) with independently authored gold labels; no patient data. Includes 18 fail-closed traps (6 stale, 6 unit, 6 missing).
- `eval/run_benchmark.py` writes the deterministic `eval/results.json` (TierZero vs flat baseline vs context-only ablation). Wall-clock timing goes to a gitignored file, so re-runs leave zero git diff.
- `tests/`: 33 offline pytest tests across 5 files.
- This is a rule-coverage and failure-mode harness, not clinical validation.
