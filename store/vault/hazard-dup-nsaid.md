---
type: Hazard
age_min: 0
domain: "duplicate"
evidence: "NSAID labels: avoid concurrent NSAIDs"
hazard_id: "HZ_DUP_NSAID"
mode: "duplicate"
n_roles: 1
name: "Duplicate NSAID therapy"
nid: "hazard-dup-nsaid"
title: "Duplicate NSAID therapy"
---
# Duplicate NSAID therapy
*Hazard* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `LEADS_TO` -> [[situation-dup-nsaid]]
- `TRIGGERS` {"role": "A"} -> [[class-nsaid]]
