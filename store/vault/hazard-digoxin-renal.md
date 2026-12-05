---
type: Hazard
age_min: 0
domain: "renal"
evidence: "Digoxin label: reduce dose in renal impairment"
hazard_id: "HZ_DIGOXIN_RENAL"
mode: "single"
n_roles: 1
name: "Digoxin and reduced eGFR"
nid: "hazard-digoxin-renal"
title: "Digoxin and reduced eGFR"
---
# Digoxin and reduced eGFR
*Hazard* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `LEADS_TO` -> [[situation-digoxin-renal]]
- `TRIGGERS` {"role": "A"} -> [[class-glycoside]]
