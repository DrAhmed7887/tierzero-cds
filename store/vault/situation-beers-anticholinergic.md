---
type: HazardousSituation
name: "Situation: Strongly anticholinergic drug in age >=65 (Beers)"
nid: "situation-beers-anticholinergic"
p1_prob: 0.3
p1_rule: "[]"
p1_safe: 0.3
p2_prob: 0.25
req_labs: "[]"
safe_rule: "[]"
severity: 3
sfmea_d: 5
sfmea_o: 6
sfmea_s: 5
situation_id: "SIT_HZ_BEERS_ANTICHOLINERGIC"
tier_fixed: "P2"
---
# Situation: Strongly anticholinergic drug in age >=65 (Beers)
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-beers-anticholinergic]]
- `MITIGATED_BY` -> [[control-advisory]]
- `MITIGATED_BY` -> [[control-hard-stop]]

## Incoming
- [[hazard-beers-anticholinergic]] -`LEADS_TO`->
