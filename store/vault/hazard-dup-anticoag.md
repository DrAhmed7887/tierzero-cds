---
type: Hazard
age_min: 0
domain: "duplicate"
evidence: "Anticoagulant labels: concurrent anticoagulants raise bleeding risk"
hazard_id: "HZ_DUP_ANTICOAG"
mode: "duplicate"
n_roles: 1
name: "Duplicate anticoagulation"
nid: "hazard-dup-anticoag"
title: "Duplicate anticoagulation"
---
# Duplicate anticoagulation
*Hazard* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `LEADS_TO` -> [[situation-dup-anticoag]]
- `TRIGGERS` {"role": "A"} -> [[class-anticoag]]
