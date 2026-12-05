---
type: HazardousSituation
name: "Situation: Ordered drug belongs to the patient's allergen class"
nid: "situation-allergy-direct"
p1_prob: 0.5
p1_rule: "[]"
p1_safe: 0.5
p2_prob: 0.3
req_labs: "[]"
safe_rule: "[]"
severity: 5
sfmea_d: 3
sfmea_o: 3
sfmea_s: 10
situation_id: "SIT_HZ_ALLERGY_DIRECT"
tier_fixed: "P1"
---
# Situation: Ordered drug belongs to the patient's allergen class
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-allergy-direct]]
- `MITIGATED_BY` -> [[control-advisory]]
- `MITIGATED_BY` -> [[control-hard-stop]]

## Incoming
- [[hazard-allergy-direct]] -`LEADS_TO`->
