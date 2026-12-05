---
type: Hazard
age_min: 0
domain: "renal"
evidence: "Enoxaparin label: dose adjustment when CrCl <30"
hazard_id: "HZ_ENOXAPARIN_RENAL"
mode: "single"
n_roles: 1
name: "Enoxaparin and reduced eGFR"
nid: "hazard-enoxaparin-renal"
title: "Enoxaparin and reduced eGFR"
---
# Enoxaparin and reduced eGFR
*Hazard* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `LEADS_TO` -> [[situation-enoxaparin-renal]]
- `TRIGGERS` {"role": "A"} -> [[class-lmwh]]
