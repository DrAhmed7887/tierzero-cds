---
type: Hazard
age_min: 0
domain: "ddi"
evidence: "FDA labels (linezolid, tramadol, triptans): serotonin syndrome warning"
hazard_id: "HZ_SEROTONIN"
mode: "roles"
n_roles: 2
name: "Serotonergic antidepressant + serotonergic adjunct"
nid: "hazard-serotonin"
title: "Serotonergic antidepressant + serotonergic adjunct"
---
# Serotonergic antidepressant + serotonergic adjunct
*Hazard* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `LEADS_TO` -> [[situation-serotonin]]
- `TRIGGERS` {"role": "A"} -> [[class-sero-ad]]
- `TRIGGERS` {"role": "B"} -> [[class-sero-adj]]
