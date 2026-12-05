---
type: HazardousSituation
name: "Situation: RAAS blocker + K-sparing diuretic + NSAID (triple whammy)"
nid: "situation-triple-whammy"
p1_prob: 0.45
p1_rule: "[[\"2823-3\", \">=\", 5.0], [\"33914-3\", \"<\", 60]]"
p1_safe: 0.2
p2_prob: 0.45
req_labs: "[\"2823-3\", \"33914-3\"]"
safe_rule: "[]"
severity: 5
sfmea_d: 4
sfmea_o: 6
sfmea_s: 9
situation_id: "SIT_HZ_TRIPLE_WHAMMY"
tier_fixed: ""
---
# Situation: RAAS blocker + K-sparing diuretic + NSAID (triple whammy)
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-triple-whammy]]
- `MITIGATED_BY` -> [[control-advisory]]
- `MITIGATED_BY` -> [[control-hard-stop]]
- `MITIGATED_BY` -> [[control-manual-lab-hold]]
- `MITIGATED_BY` -> [[control-stale-hold]]
- `MITIGATED_BY` -> [[control-unit-interlock]]
- `REQUIRES_LAB` -> [[lab-2823-3]]
- `REQUIRES_LAB` -> [[lab-33914-3]]

## Incoming
- [[hazard-triple-whammy]] -`LEADS_TO`->
