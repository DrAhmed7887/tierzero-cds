---
type: HazardousSituation
name: "Situation: Anticoagulant + NSAID"
nid: "situation-anticoag-nsaid"
p1_prob: 0.3
p1_rule: "[]"
p1_safe: 0.3
p2_prob: 0.35
req_labs: "[]"
safe_rule: "[]"
severity: 5
sfmea_d: 5
sfmea_o: 6
sfmea_s: 9
situation_id: "SIT_HZ_ANTICOAG_NSAID"
tier_fixed: "P1"
---
# Situation: Anticoagulant + NSAID
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-anticoag-nsaid]]
- `MITIGATED_BY` -> [[control-advisory]]
- `MITIGATED_BY` -> [[control-hard-stop]]

## Incoming
- [[hazard-anticoag-nsaid]] -`LEADS_TO`->
