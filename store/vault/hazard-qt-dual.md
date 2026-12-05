---
type: Hazard
age_min: 0
domain: "ddi"
evidence: "Known-risk QT drug labels (citalopram, haloperidol, ondansetron, amiodarone, clarithromycin)"
hazard_id: "HZ_QT_DUAL"
mode: "count"
n_roles: 1
name: "Two QTc-prolonging agents"
nid: "hazard-qt-dual"
title: "Two QTc-prolonging agents"
---
# Two QTc-prolonging agents
*Hazard* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `LEADS_TO` -> [[situation-qt-dual]]
- `TRIGGERS` {"role": "A"} -> [[class-qt]]
