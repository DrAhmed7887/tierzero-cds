---
type: Hazard
age_min: 0
domain: "ddi"
evidence: "FDA labels (DOACs, warfarin): antiplatelet bleeding warning"
hazard_id: "HZ_ANTICOAG_APLT"
mode: "roles"
n_roles: 2
name: "Anticoagulant + antiplatelet"
nid: "hazard-anticoag-aplt"
title: "Anticoagulant + antiplatelet"
---
# Anticoagulant + antiplatelet
*Hazard* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `LEADS_TO` -> [[situation-anticoag-aplt]]
- `TRIGGERS` {"role": "A"} -> [[class-anticoag]]
- `TRIGGERS` {"role": "B"} -> [[class-antiplatelet]]
