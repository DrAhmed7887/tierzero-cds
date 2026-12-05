---
type: HazardousSituation
name: "Situation: Factor Xa inhibitor + combined P-gp/strong CYP3A4 inhibitor"
nid: "situation-doac-3a4"
p1_prob: 0.3
p1_rule: "[]"
p1_safe: 0.3
p2_prob: 0.35
req_labs: "[]"
safe_rule: "[]"
severity: 4
sfmea_d: 5
sfmea_o: 5
sfmea_s: 8
situation_id: "SIT_HZ_DOAC_3A4"
tier_fixed: "P1"
---
# Situation: Factor Xa inhibitor + combined P-gp/strong CYP3A4 inhibitor
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-doac-3a4]]
- `MITIGATED_BY` -> [[control-advisory]]
- `MITIGATED_BY` -> [[control-hard-stop]]

## Incoming
- [[hazard-doac-3a4]] -`LEADS_TO`->
