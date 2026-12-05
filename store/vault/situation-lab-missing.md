---
type: HazardousSituation
name: "Situation: Required lab absent"
nid: "situation-lab-missing"
p1_prob: 0.4
p1_rule: "[]"
p1_safe: 0.4
p2_prob: 0.4
req_labs: "[]"
safe_rule: "[]"
severity: 5
sfmea_d: 3
sfmea_o: 5
sfmea_s: 9
situation_id: "SIT_HZ_LAB_MISSING"
tier_fixed: "P1"
---
# Situation: Required lab absent
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-lab-missing]]
- `MITIGATED_BY` -> [[control-manual-lab-hold]]

## Incoming
- [[hazard-lab-missing]] -`LEADS_TO`->
