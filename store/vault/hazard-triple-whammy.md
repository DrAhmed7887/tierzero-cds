---
type: Hazard
age_min: 0
domain: "ddi"
evidence: "FDA labels: combined RAAS + diuretic + NSAID renal/hyperkalaemia warnings"
hazard_id: "HZ_TRIPLE_WHAMMY"
mode: "roles"
n_roles: 3
name: "RAAS blocker + K-sparing diuretic + NSAID (triple whammy)"
nid: "hazard-triple-whammy"
title: "RAAS blocker + K-sparing diuretic + NSAID (triple whammy)"
---
# RAAS blocker + K-sparing diuretic + NSAID (triple whammy)
*Hazard* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `LEADS_TO` -> [[situation-triple-whammy]]
- `TRIGGERS` {"role": "A"} -> [[class-raas]]
- `TRIGGERS` {"role": "B"} -> [[class-ksparing]]
- `TRIGGERS` {"role": "C"} -> [[class-nsaid]]
