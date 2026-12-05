---
type: Hazard
age_min: 0
domain: "ddi"
evidence: "FDA labels: NSAID + ACEi/ARB renal warning"
hazard_id: "HZ_RAAS_NSAID"
mode: "roles"
n_roles: 2
name: "RAAS blocker + NSAID"
nid: "hazard-raas-nsaid"
title: "RAAS blocker + NSAID"
---
# RAAS blocker + NSAID
*Hazard* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `LEADS_TO` -> [[situation-raas-nsaid]]
- `TRIGGERS` {"role": "A"} -> [[class-raas]]
- `TRIGGERS` {"role": "B"} -> [[class-nsaid]]
