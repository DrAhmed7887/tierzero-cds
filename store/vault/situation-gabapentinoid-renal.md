---
type: HazardousSituation
name: "Situation: Gabapentinoid and reduced eGFR"
nid: "situation-gabapentinoid-renal"
p1_prob: 0.3
p1_rule: "[[\"33914-3\", \"<\", 15]]"
p1_safe: 0.03
p2_prob: 0.3
req_labs: "[\"33914-3\"]"
safe_rule: "[[\"33914-3\", \">=\", 60]]"
severity: 3
sfmea_d: 3
sfmea_o: 4
sfmea_s: 6
situation_id: "SIT_HZ_GABAPENTINOID_RENAL"
tier_fixed: ""
---
# Situation: Gabapentinoid and reduced eGFR
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-gabapentinoid-renal]]
- `MITIGATED_BY` -> [[control-advisory]]
- `MITIGATED_BY` -> [[control-hard-stop]]
- `MITIGATED_BY` -> [[control-manual-lab-hold]]
- `MITIGATED_BY` -> [[control-passive]]
- `MITIGATED_BY` -> [[control-stale-hold]]
- `MITIGATED_BY` -> [[control-unit-interlock]]
- `REQUIRES_LAB` -> [[lab-33914-3]]

## Incoming
- [[hazard-gabapentinoid-renal]] -`LEADS_TO`->
