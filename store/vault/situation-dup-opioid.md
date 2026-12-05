---
type: HazardousSituation
name: "Situation: Duplicate opioid therapy"
nid: "situation-dup-opioid"
p1_prob: 0.25
p1_rule: "[]"
p1_safe: 0.25
p2_prob: 0.3
req_labs: "[]"
safe_rule: "[]"
severity: 5
sfmea_d: 5
sfmea_o: 6
sfmea_s: 9
situation_id: "SIT_HZ_DUP_OPIOID"
tier_fixed: "P1"
---
# Situation: Duplicate opioid therapy
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-dup-opioid]]
- `MITIGATED_BY` -> [[control-advisory]]
- `MITIGATED_BY` -> [[control-hard-stop]]

## Incoming
- [[hazard-dup-opioid]] -`LEADS_TO`->
