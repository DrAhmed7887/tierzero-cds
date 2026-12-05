---
type: Hazard
age_min: 0
domain: "ddi"
evidence: "Apixaban/rivaroxaban labels: avoid combined P-gp + strong CYP3A4 inhibitors (ketoconazole)"
hazard_id: "HZ_DOAC_3A4"
mode: "roles"
n_roles: 2
name: "Factor Xa inhibitor + combined P-gp/strong CYP3A4 inhibitor"
nid: "hazard-doac-3a4"
title: "Factor Xa inhibitor + combined P-gp/strong CYP3A4 inhibitor"
---
# Factor Xa inhibitor + combined P-gp/strong CYP3A4 inhibitor
*Hazard* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `LEADS_TO` -> [[situation-doac-3a4]]
- `TRIGGERS` {"role": "A"} -> [[class-fxa]]
- `TRIGGERS` {"role": "B"} -> [[class-combined-pgp-3a4]]
