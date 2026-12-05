---
type: HazardousSituation
name: "Situation: Enoxaparin and reduced eGFR"
nid: "situation-enoxaparin-renal"
p1_prob: 0.35
p1_rule: "[[\"33914-3\", \"<\", 30]]"
p1_safe: 0.02
p2_prob: 0.3
req_labs: "[\"33914-3\"]"
safe_rule: "[[\"33914-3\", \">=\", 30]]"
severity: 4
sfmea_d: 3
sfmea_o: 4
sfmea_s: 8
situation_id: "SIT_HZ_ENOXAPARIN_RENAL"
tier_fixed: ""
---
# Situation: Enoxaparin and reduced eGFR
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-enoxaparin-renal]]
- `MITIGATED_BY` -> [[control-advisory]]
- `MITIGATED_BY` -> [[control-hard-stop]]
- `MITIGATED_BY` -> [[control-manual-lab-hold]]
- `MITIGATED_BY` -> [[control-passive]]
- `MITIGATED_BY` -> [[control-stale-hold]]
- `MITIGATED_BY` -> [[control-unit-interlock]]
- `REQUIRES_LAB` -> [[lab-33914-3]]

## Incoming
- [[hazard-enoxaparin-renal]] -`LEADS_TO`->
