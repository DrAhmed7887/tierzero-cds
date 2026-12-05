---
type: HazardousSituation
name: "Situation: Duplicate beta-blocker therapy"
nid: "situation-dup-betablocker"
p1_prob: 0.2
p1_rule: "[]"
p1_safe: 0.2
p2_prob: 0.25
req_labs: "[]"
safe_rule: "[]"
severity: 3
sfmea_d: 5
sfmea_o: 5
sfmea_s: 6
situation_id: "SIT_HZ_DUP_BETABLOCKER"
tier_fixed: "P2"
---
# Situation: Duplicate beta-blocker therapy
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-dup-betablocker]]
- `MITIGATED_BY` -> [[control-advisory]]
- `MITIGATED_BY` -> [[control-hard-stop]]

## Incoming
- [[hazard-dup-betablocker]] -`LEADS_TO`->
