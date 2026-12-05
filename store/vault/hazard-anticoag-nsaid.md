---
type: Hazard
age_min: 0
domain: "ddi"
evidence: "FDA labels (warfarin, DOACs): NSAID bleeding warning"
hazard_id: "HZ_ANTICOAG_NSAID"
mode: "roles"
n_roles: 2
name: "Anticoagulant + NSAID"
nid: "hazard-anticoag-nsaid"
title: "Anticoagulant + NSAID"
---
# Anticoagulant + NSAID
*Hazard* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `LEADS_TO` -> [[situation-anticoag-nsaid]]
- `TRIGGERS` {"role": "A"} -> [[class-anticoag]]
- `TRIGGERS` {"role": "B"} -> [[class-nsaid]]
