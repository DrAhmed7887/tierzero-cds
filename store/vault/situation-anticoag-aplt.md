---
type: HazardousSituation
name: "Situation: Anticoagulant + antiplatelet"
nid: "situation-anticoag-aplt"
p1_prob: 0.25
p1_rule: "[[\"33914-3\", \"<\", 30]]"
p1_safe: 0.25
p2_prob: 0.3
req_labs: "[\"33914-3\"]"
safe_rule: "[]"
severity: 4
sfmea_d: 5
sfmea_o: 6
sfmea_s: 8
situation_id: "SIT_HZ_ANTICOAG_APLT"
tier_fixed: ""
---
# Situation: Anticoagulant + antiplatelet
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-anticoag-aplt]]
- `MITIGATED_BY` -> [[control-advisory]]
- `MITIGATED_BY` -> [[control-hard-stop]]
- `MITIGATED_BY` -> [[control-manual-lab-hold]]
- `MITIGATED_BY` -> [[control-stale-hold]]
- `MITIGATED_BY` -> [[control-unit-interlock]]
- `REQUIRES_LAB` -> [[lab-33914-3]]

## Incoming
- [[hazard-anticoag-aplt]] -`LEADS_TO`->
