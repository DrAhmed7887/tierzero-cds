---
type: Hazard
age_min: 0
domain: "ddi"
evidence: "FDA labels (ACEi/ARB, spironolactone): hyperkalaemia warning"
hazard_id: "HZ_RAAS_KSP"
mode: "roles"
n_roles: 2
name: "RAAS blocker + potassium-sparing diuretic"
nid: "hazard-raas-ksp"
title: "RAAS blocker + potassium-sparing diuretic"
---
# RAAS blocker + potassium-sparing diuretic
*Hazard* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `LEADS_TO` -> [[situation-raas-ksp]]
- `TRIGGERS` {"role": "A"} -> [[class-raas]]
- `TRIGGERS` {"role": "B"} -> [[class-ksparing]]
