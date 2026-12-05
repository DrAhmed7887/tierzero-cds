---
type: Hazard
age_min: 0
domain: "ddi"
evidence: "FDA boxed warning (2016): concomitant opioids and benzodiazepines"
hazard_id: "HZ_OPIOID_BENZO"
mode: "roles"
n_roles: 2
name: "Opioid + benzodiazepine"
nid: "hazard-opioid-benzo"
title: "Opioid + benzodiazepine"
---
# Opioid + benzodiazepine
*Hazard* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `LEADS_TO` -> [[situation-opioid-benzo]]
- `TRIGGERS` {"role": "A"} -> [[class-opioid]]
- `TRIGGERS` {"role": "B"} -> [[class-benzo]]
