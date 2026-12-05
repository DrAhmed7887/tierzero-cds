---
type: HazardousSituation
name: "Situation: Two QTc-prolonging agents"
nid: "situation-qt-dual"
p1_prob: 0.2
p1_rule: "[[\"8634-8\", \">\", 500]]"
p1_safe: 0.2
p2_prob: 0.2
req_labs: "[\"8634-8\"]"
safe_rule: "[]"
severity: 5
sfmea_d: 5
sfmea_o: 4
sfmea_s: 9
situation_id: "SIT_HZ_QT_DUAL"
tier_fixed: ""
---
# Situation: Two QTc-prolonging agents
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-qt-dual]]
- `MITIGATED_BY` -> [[control-advisory]]
- `MITIGATED_BY` -> [[control-hard-stop]]
- `MITIGATED_BY` -> [[control-manual-lab-hold]]
- `MITIGATED_BY` -> [[control-stale-hold]]
- `MITIGATED_BY` -> [[control-unit-interlock]]
- `REQUIRES_LAB` -> [[lab-8634-8]]

## Incoming
- [[hazard-qt-dual]] -`LEADS_TO`->
