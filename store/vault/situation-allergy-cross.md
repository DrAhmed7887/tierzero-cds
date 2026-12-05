---
type: HazardousSituation
name: "Situation: Ordered drug is in a class that cross-reacts with the allergen class"
nid: "situation-allergy-cross"
p1_prob: 0.1
p1_rule: "[]"
p1_safe: 0.1
p2_prob: 0.3
req_labs: "[]"
safe_rule: "[]"
severity: 5
sfmea_d: 4
sfmea_o: 3
sfmea_s: 10
situation_id: "SIT_HZ_ALLERGY_CROSS"
tier_fixed: "P2"
---
# Situation: Ordered drug is in a class that cross-reacts with the allergen class
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-allergy-cross]]
- `MITIGATED_BY` -> [[control-advisory]]
- `MITIGATED_BY` -> [[control-hard-stop]]

## Incoming
- [[hazard-allergy-cross]] -`LEADS_TO`->
