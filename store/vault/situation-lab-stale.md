---
type: HazardousSituation
name: "Situation: Lab older than 24 h used as current context"
nid: "situation-lab-stale"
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
situation_id: "SIT_HZ_LAB_STALE"
tier_fixed: "P1"
---
# Situation: Lab older than 24 h used as current context
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-lab-stale]]
- `MITIGATED_BY` -> [[control-stale-hold]]

## Incoming
- [[hazard-lab-stale]] -`LEADS_TO`->
