# JUDGES: TierZero CDS (Relate by Neo4j Hackathon)

**30-second judge path:** open [`index.html`](index.html) or [`web/index.html`](web/index.html) (no install, no login) → **S1** (passive note vs flat pop-up) → **Break My Ward: Inject Stale Lab** or **Unit Mismatch** (fail-closed hold) → **Attempt Unauthorized Override** (blocked) → sign, approve, **Undo** (SHA-256 chain).

**2-minute terminal path** (offline, no keys; setup in [`README.md`](README.md)):

```bash
.venv/bin/tierzero inspect                  # read-only view of store/tierzero.rl
.venv/bin/python eval/run_benchmark.py      # 120-case harness -> eval/results.json, zero drift
.venv/bin/pytest -v                         # 33 passed
```

## Devpost criteria → evidence

| Criterion (weight) | Evidence files | What to check |
|---|---|---|
| **Relate and connected context (30%)** | [`docs/workflow.svg`](docs/workflow.svg), [`src/tierzero/graph_store.py`](src/tierzero/graph_store.py), [`store/tierzero.rl`](store/tierzero.rl), [`store/vault/`](store/vault/) | Single-file `.rl` store (69 drugs, 57 classes, 106 `[:IS_A]` edges, 455 relationships); six Cypher traversals (`CY_ROLES` `[:IS_A*1..4]`, `CY_DUP`, `CY_ALLERGY_DIRECT`, `CY_ALLERGY_CROSS`, `CY_SITUATION`, `CY_CONTROL`); holds and audit nodes live in the same graph; 321-note `[[wikilink]]` vault exported by Cypher. |
| **Functionality and completeness (25%)** | [`src/tierzero/engine.py`](src/tierzero/engine.py), [`src/tierzero/cli.py`](src/tierzero/cli.py), [`tests/`](tests/) | 4 safety domains (DDI, renal, allergy, duplicate); fail-closed `StaleLabCacheError` / `UnitMismatchError` / `MissingLabError`; HITL `HoldQueue` with undo; CLI `inspect`, `check`, `evaluate`, `benchmark`; 33 offline tests pass. |
| **Usefulness (20%)** | [`eval/results.json`](eval/results.json), [`web/index.html`](web/index.html) | On the `n = 120` harness (curated open vignettes, no patient data, not clinical validation): **0/63** P1 silent drops and **0/45** context-safe pop-ups vs **24/63** and **33/45** flat; modelled **36.7 min** saved per 100 context-safe orders. |
| **Documentation and reproducibility (15%)** | [`README.md`](README.md), [`CLAIMS.md`](CLAIMS.md), [`pyproject.toml`](pyproject.toml) | Offline setup in two commands; deterministic `eval/results.json`; every number traced to a file in `CLAIMS.md`; 5-bullet Limits. |
| **Creativity (10%)** | [`web/index.html`](web/index.html), [`src/tierzero/engine.py`](src/tierzero/engine.py) | "Break My Ward" live fault injector; context-only ablation shows lab gates prevent **13/63** silent drops; ISO 14971 risk chain decides whether an alert interrupts. |

## Sponsor products used

- **`relate-db>=1.4.0`** (store built on 1.4.0, tested on 1.4.0 and 1.5.0): `relate.connect()` in [`src/tierzero/graph_store.py`](src/tierzero/graph_store.py) is the only runtime store — ontology, encounters, Cypher traversal, holds and audit nodes — as one `.rl` file ([`store/tierzero.rl`](store/tierzero.rl)).
- **Cypher-exported Markdown vault:** 321 `[[wikilink]]` notes in [`store/vault/`](store/vault/), readable without any tooling.

Demo video script and claim map: [`video/DEMO_SCRIPT_90S.md`](video/DEMO_SCRIPT_90S.md).
