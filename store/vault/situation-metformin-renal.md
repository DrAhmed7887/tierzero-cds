---
type: HazardousSituation
name: "Situation: Metformin and reduced eGFR"
nid: "situation-metformin-renal"
p1_prob: 0.4
p1_rule: "[[\"33914-3\", \"<\", 30]]"
p1_safe: 0.03
p2_prob: 0.3
req_labs: "[\"33914-3\"]"
safe_rule: "[[\"33914-3\", \">=\", 45]]"
severity: 4
sfmea_d: 3
sfmea_o: 4
sfmea_s: 8
situation_id: "SIT_HZ_METFORMIN_RENAL"
tier_fixed: ""
---
# Situation: Metformin and reduced eGFR
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-metformin-renal]]
- `MITIGATED_BY` -> [[control-advisory]]
- `MITIGATED_BY` -> [[control-hard-stop]]
- `MITIGATED_BY` -> [[control-manual-lab-hold]]
- `MITIGATED_BY` -> [[control-passive]]
- `MITIGATED_BY` -> [[control-stale-hold]]
- `MITIGATED_BY` -> [[control-unit-interlock]]
- `REQUIRES_LAB` -> [[lab-33914-3]]

## Incoming
- [[hazard-metformin-renal]] -`LEADS_TO`->
