# TierZero CDS: 90-second demo video (storyboard + narration)

Research prototype. Every number below comes from `eval/results.json` (see the Claim-to-Script table). Spoken total: **206 words** (26 + 30 + 38 + 45 + 42 + 25) at about 145-150 wpm (counted as whitespace-separated tokens of the narration text; confirm duration with `ffprobe` after TTS). Beat boundaries sit on sentence pauses, so they may drift 1-2 s from the nominal clock; the 90 s total is fixed.

## 1. Production tool stack

| Job | Tool | Notes |
|---|---|---|
| Voiceover | **ElevenLabs** (TTS voiceover) | Narration is about 1,390 characters; render once and keep the file. |
| Motion and assembly | **Remotion**, local open-source path (Motion.dev / Motion Canvas only if needed) | Remotion V2 gate: alternate Dark and Light scenes; animated SVG/node flows; zoomed real UI captures with external callout chips; captions at root level; one continuous 6 px bottom progress bar; strictly sequential, non-overlapping `<Sequence>` blocks (no nested `SceneShell` durations). |
| UI and terminal capture | **Playwright** at 1920x1080 (headless or headed) on `web/index.html` (zero install, logged out); clean terminal recording of `.venv/bin/python eval/run_benchmark.py` and `.venv/bin/pytest -v` | Capture UI clicks as separate clips per beat so Remotion owns the timing. |

## 2. Beat-by-beat storyboard and verbatim narration

| Time | Beat | Words |
|---|---|---|
| 0:00–0:10 | Hook | 26 |
| 0:10–0:28 | S1 context-safe downgrade | 30 |
| 0:28–0:46 | Break My Ward | 38 |
| 0:46–1:06 | S2 triple whammy + HITL | 45 |
| 1:06–1:21 | Terminal proof | 42 |
| 1:21–1:30 | Honest scope & close | 25 |

On-screen caption chip, visible for the whole video: `n=120 curated open-guideline test harness · no patient data · not clinical validation`.

**0:00–0:10 · Hook** (26 words)
> Pharmacists override over 90% of drug alerts, wasting 36.7 modelled minutes per 100 safe orders. TierZero on Relate by Neo4j: zero silent drops, zero safe pop-ups.

**0:10–0:28 · S1 context-safe downgrade** (30 words)
> Scenario one: lisinopril plus spironolactone, potassium 4.1, eGFR 78. A flat baseline interrupts. TierZero walks the graph, confirms fresh labs, and downgrades to a passive chart note, avoiding the pop-up.

**0:28–0:46 · Break My Ward** (38 words)
> Now break the ward. Inject a thirty-one-hour-old lab: StaleLabCacheError, instant priority-one hard stop. Inject a unit mismatch, milligrams per decilitre: UnitMismatchError, fail closed. Neither guesses; both stop. Without lab integrity checks, thirteen of 63 critical orders drop silently.

**0:46–1:06 · S2 triple whammy + HITL** (45 words)
> Scenario two: lisinopril, spironolactone and ibuprofen, potassium 5.6. The triple whammy scores ISO 14971 risk 1.0125. A blank-rationale override is blocked by OverrideGateError. With a signed rationale of twelve characters or more, approve, then undo. Every decision is appended to a SHA-256 hash-chained audit trail.

**1:06–1:21 · Terminal proof** (42 words)
> Under the hood: a real Relate store, 236 kilobytes, 69 drugs, 57 classes, 106 is-a edges, exported to 321 wikilinked notes. The offline benchmark runs in under five milliseconds with zero drift, zero API keys, and all 33 offline pytest tests pass.

**1:21–1:30 · Honest scope & close** (25 words)
> Scope: curated open-guideline test harness, no patient data, not clinical validation. Research prototype, Apache 2.0. Try the live demo and read the source on GitHub.

### Visuals per beat

1. **Hook (buyer + stake + verdict):** `web/index.html` Screen 1, KPI banner. Buyer: on-call clinical pharmacist. Stake: more than 90% of CDSS alerts overridden (`PMID:38899788`); a modelled 36.7 min per 100 context-safe orders. Verdict spoken: zero silent drops (0/63), zero safe pop-ups (0/45); `18/18` lab traps and `< 5 ms` stay on screen as KPI chips; `< 5 ms` is spoken in Beat 5.
2. **S1:** click S1 (`lisinopril + spironolactone`, `K+ 4.1 mmol/L`, `eGFR 78`). Show the passive chart note beside the flat-baseline interruptive pop-up, then zoom into the SVG `[:IS_A*1..4]` graph and the `CY_ROLES` Cypher query (external callout chip).
3. **Break My Ward:** click `Inject Stale Lab (31h > 24h)` (`StaleLabCacheError`, `PRIORITY-1 HARD-STOP`), then `Inject Unit Mismatch (mg/dL)` (`UnitMismatchError`). Callout chip: context-only ablation 13/63 (20.6%) silent drops.
4. **S2 + HITL:** click S2 (`lisinopril + spironolactone + ibuprofen`, `K+ 5.6`). Highlight ISO 14971 `P = P1 x P2`, `Risk = 1.0125`. Click `Attempt Unauthorized Override (Blank Rationale)` (red `OverrideGateError`), `Fill Sample Clinical Rationale` (12+ chars), `Approve Override`, `Undo Last Decision`; zoom into the audit trail (`hash` to `prev_hash`).
5. **Terminal proof:** show `store/tierzero.rl` (236 KB), `store/vault/drug-lisinopril.md` (321 `[[wikilink]]` notes), run `.venv/bin/python eval/run_benchmark.py` (exit 0, `< 5 ms` band, then `git diff --exit-code eval/results.json` shows zero drift) and `.venv/bin/pytest -v`.
6. **Close:** scope limits and a card with the GitHub repo and live demo URL (repo and live demo URL shown on end card, or a pointer to `web/index.html`).

## 3. Claim-to-script verification table

| Spoken claim | Value | Source |
|---|---|---|
| Offline tests | 33 passed (spoken as "all 33 offline pytest tests pass") | `.venv/bin/pytest -v`; `CLAIMS.md` section 3 |
| Alerts overridden | over 90% | `README.md` evidence anchors, `PMID:38899788` |
| Priority-1 silent drops | 0/63 (0.0%) | `eval/results.json` `priority1_silent_drop.tierzero`; `CLAIMS.md` |
| Safe pop-ups | 0/45 (0.0%) | `eval/results.json` `context_safe_popups.tierzero` |
| Lab traps caught | 18/18 (100.0%) | `eval/results.json` `fail_closed_traps.tierzero` |
| Latency | `< 5 ms` band | `eval/results.json` `latency_band_ms`; latest warm run in `web/data.js` `latency_latest_ms` |
| Modelled time saved | 36.7 min per 100 context-safe orders | `eval/results.json` `review_time_model` (modelled at 30 s per avoided modal) |
| Ablation silent drops | 13/63 (20.6%) | `eval/results.json` `priority1_silent_drop.context_only_ablation` |
| ISO 14971 risk, S2 | 1.0125 | `web/data.js` S2 result; `src/tierzero/ontology.py` |
| Store size and counts | 236 KB, 69 drugs, 57 classes, 106 `IS_A` | `CLAIMS.md` section 2 |
| Vault notes | 321 | `CLAIMS.md` section 2 |
| Rationale gate | 12+ characters | `web/index.html` override gate |
| Licence | Apache 2.0 | `LICENSE` |

Re-check every row against the files immediately before recording; the table is a map, not proof.

## 4. Pre-render QC checklist

- [ ] Recount the narration words (`wc -w` on the TTS text): 206 in total, equal to the table above (26 / 30 / 38 / 45 / 42 / 25).
- [ ] After TTS, `ffprobe` duration is 84-90 s (206 words is about 85 s of speech; pad the close, not the hook); no clip is cut mid-sentence.
- [ ] `ffmpeg -i out.mp4 -af silencedetect=noise=-35dB:d=0.3 -f null -`: each beat boundary and caption change lands on a sentence pause.
- [ ] `ffmpeg -i out.mp4 -vf "blackdetect=d=0.1:pix_th=0.10" -an -f null -`: no black frames (gaps between `<Sequence>` blocks show up here).
- [ ] `ffmpeg -i out.mp4 -af volumedetect -f null -`: mean about -16 to -20 dB, max under -1 dB.
- [ ] Stills at each beat boundary (0:10, 0:28, 0:46, 1:06, 1:21): caption chip present, progress bar continuous, no overlapping scenes.
- [ ] Dark and Light scenes alternate; callout chips sit outside the zoomed UI capture.
- [ ] Final KPI numbers on screen match the Claim-to-Script table; scope chip never disappears.
- [ ] Repo URL card uses the real published URL.
