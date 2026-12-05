---
type: HazardousSituation
name: "Situation: Duplicate anticoagulation"
nid: "situation-dup-anticoag"
p1_prob: 0.3
p1_rule: "[]"
p1_safe: 0.3
p2_prob: 0.4
req_labs: "[]"
safe_rule: "[]"
severity: 5
sfmea_d: 4
sfmea_o: 5
sfmea_s: 10
situation_id: "SIT_HZ_DUP_ANTICOAG"
tier_fixed: "P1"
---
# Situation: Duplicate anticoagulation
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-dup-anticoag]]
- `MITIGATED_BY` -> [[control-advisory]]
- `MITIGATED_BY` -> [[control-hard-stop]]

## Incoming
- [[hazard-dup-anticoag]] -`LEADS_TO`->
