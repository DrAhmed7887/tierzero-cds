---
type: HazardousSituation
name: "Situation: Opioid + benzodiazepine"
nid: "situation-opioid-benzo"
p1_prob: 0.3
p1_rule: "[]"
p1_safe: 0.3
p2_prob: 0.3
req_labs: "[]"
safe_rule: "[]"
severity: 5
sfmea_d: 4
sfmea_o: 6
sfmea_s: 10
situation_id: "SIT_HZ_OPIOID_BENZO"
tier_fixed: "P1"
---
# Situation: Opioid + benzodiazepine
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-opioid-benzo]]
- `MITIGATED_BY` -> [[control-advisory]]
- `MITIGATED_BY` -> [[control-hard-stop]]

## Incoming
- [[hazard-opioid-benzo]] -`LEADS_TO`->
