---
type: HazardousSituation
name: "Situation: Lab value reported in the wrong unit"
nid: "situation-lab-unit"
p1_prob: 0.5
p1_rule: "[]"
p1_safe: 0.5
p2_prob: 0.5
req_labs: "[]"
safe_rule: "[]"
severity: 5
sfmea_d: 2
sfmea_o: 4
sfmea_s: 10
situation_id: "SIT_HZ_LAB_UNIT"
tier_fixed: "P1"
---
# Situation: Lab value reported in the wrong unit
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-lab-unit]]
- `MITIGATED_BY` -> [[control-unit-interlock]]

## Incoming
- [[hazard-lab-unit]] -`LEADS_TO`->
