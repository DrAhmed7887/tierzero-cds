---
type: HazardousSituation
name: "Situation: Serotonergic antidepressant + serotonergic adjunct"
nid: "situation-serotonin"
p1_prob: 0.15
p1_rule: "[]"
p1_safe: 0.15
p2_prob: 0.3
req_labs: "[]"
safe_rule: "[]"
severity: 4
sfmea_d: 6
sfmea_o: 4
sfmea_s: 8
situation_id: "SIT_HZ_SEROTONIN"
tier_fixed: "P1"
---
# Situation: Serotonergic antidepressant + serotonergic adjunct
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-serotonin]]
- `MITIGATED_BY` -> [[control-advisory]]
- `MITIGATED_BY` -> [[control-hard-stop]]

## Incoming
- [[hazard-serotonin]] -`LEADS_TO`->
