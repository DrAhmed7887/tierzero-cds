---
type: Hazard
age_min: 0
domain: "renal"
evidence: "FDA metformin label (2016): contraindicated eGFR <30"
hazard_id: "HZ_METFORMIN_RENAL"
mode: "single"
n_roles: 1
name: "Metformin and reduced eGFR"
nid: "hazard-metformin-renal"
title: "Metformin and reduced eGFR"
---
# Metformin and reduced eGFR
*Hazard* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `LEADS_TO` -> [[situation-metformin-renal]]
- `TRIGGERS` {"role": "A"} -> [[class-biguanide]]
