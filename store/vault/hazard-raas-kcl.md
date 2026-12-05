---
type: Hazard
age_min: 0
domain: "ddi"
evidence: "FDA labels: potassium supplements with ACEi/ARB"
hazard_id: "HZ_RAAS_KCL"
mode: "roles"
n_roles: 2
name: "RAAS blocker + potassium supplement"
nid: "hazard-raas-kcl"
title: "RAAS blocker + potassium supplement"
---
# RAAS blocker + potassium supplement
*Hazard* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `LEADS_TO` -> [[situation-raas-kcl]]
- `TRIGGERS` {"role": "A"} -> [[class-raas]]
- `TRIGGERS` {"role": "B"} -> [[class-ksupp]]
