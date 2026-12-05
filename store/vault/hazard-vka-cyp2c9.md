---
type: Hazard
age_min: 0
domain: "ddi"
evidence: "Warfarin label: CYP2C9 inhibitors raise INR"
hazard_id: "HZ_VKA_CYP2C9"
mode: "roles"
n_roles: 2
name: "Warfarin + CYP2C9 inhibitor (fluconazole/amiodarone/SMX)"
nid: "hazard-vka-cyp2c9"
title: "Warfarin + CYP2C9 inhibitor (fluconazole/amiodarone/SMX)"
---
# Warfarin + CYP2C9 inhibitor (fluconazole/amiodarone/SMX)
*Hazard* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `LEADS_TO` -> [[situation-vka-cyp2c9]]
- `TRIGGERS` {"role": "A"} -> [[class-vka]]
- `TRIGGERS` {"role": "B"} -> [[class-cyp2c9-inh]]
