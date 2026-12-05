---
type: HazardousSituation
name: "Situation: Duplicate NSAID therapy"
nid: "situation-dup-nsaid"
p1_prob: 0.3
p1_rule: "[]"
p1_safe: 0.3
p2_prob: 0.25
req_labs: "[]"
safe_rule: "[]"
severity: 3
sfmea_d: 5
sfmea_o: 6
sfmea_s: 6
situation_id: "SIT_HZ_DUP_NSAID"
tier_fixed: "P2"
---
# Situation: Duplicate NSAID therapy
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-dup-nsaid]]
- `MITIGATED_BY` -> [[control-advisory]]
- `MITIGATED_BY` -> [[control-hard-stop]]

## Incoming
- [[hazard-dup-nsaid]] -`LEADS_TO`->
