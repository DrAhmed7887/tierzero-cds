---
type: HazardousSituation
name: "Situation: RAAS blocker + potassium supplement"
nid: "situation-raas-kcl"
p1_prob: 0.25
p1_rule: "[[\"2823-3\", \">=\", 5.0], [\"33914-3\", \"<\", 30]]"
p1_safe: 0.02
p2_prob: 0.4
req_labs: "[\"2823-3\", \"33914-3\"]"
safe_rule: "[[\"2823-3\", \"<=\", 4.5], [\"33914-3\", \">=\", 60]]"
severity: 4
sfmea_d: 4
sfmea_o: 5
sfmea_s: 8
situation_id: "SIT_HZ_RAAS_KCL"
tier_fixed: ""
---
# Situation: RAAS blocker + potassium supplement
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-raas-kcl]]
- `MITIGATED_BY` -> [[control-advisory]]
- `MITIGATED_BY` -> [[control-hard-stop]]
- `MITIGATED_BY` -> [[control-manual-lab-hold]]
- `MITIGATED_BY` -> [[control-passive]]
- `MITIGATED_BY` -> [[control-stale-hold]]
- `MITIGATED_BY` -> [[control-unit-interlock]]
- `REQUIRES_LAB` -> [[lab-2823-3]]
- `REQUIRES_LAB` -> [[lab-33914-3]]

## Incoming
- [[hazard-raas-kcl]] -`LEADS_TO`->
