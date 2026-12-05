---
type: HazardousSituation
name: "Situation: Dual RAAS blockade (ACEi + ARB)"
nid: "situation-dup-raas"
p1_prob: 0.3
p1_rule: "[[\"2823-3\", \">=\", 5.0], [\"33914-3\", \"<\", 30]]"
p1_safe: 0.3
p2_prob: 0.35
req_labs: "[\"2823-3\", \"33914-3\"]"
safe_rule: "[]"
severity: 4
sfmea_d: 4
sfmea_o: 5
sfmea_s: 8
situation_id: "SIT_HZ_DUP_RAAS"
tier_fixed: ""
---
# Situation: Dual RAAS blockade (ACEi + ARB)
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-dup-raas]]
- `MITIGATED_BY` -> [[control-advisory]]
- `MITIGATED_BY` -> [[control-hard-stop]]
- `MITIGATED_BY` -> [[control-manual-lab-hold]]
- `MITIGATED_BY` -> [[control-stale-hold]]
- `MITIGATED_BY` -> [[control-unit-interlock]]
- `REQUIRES_LAB` -> [[lab-2823-3]]
- `REQUIRES_LAB` -> [[lab-33914-3]]

## Incoming
- [[hazard-dup-raas]] -`LEADS_TO`->
