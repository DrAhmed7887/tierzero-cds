---
type: HazardousSituation
name: "Situation: Warfarin + CYP2C9 inhibitor (fluconazole/amiodarone/SMX)"
nid: "situation-vka-cyp2c9"
p1_prob: 0.35
p1_rule: "[[\"6301-6\", \">\", 3.0]]"
p1_safe: 0.35
p2_prob: 0.4
req_labs: "[\"6301-6\"]"
safe_rule: "[]"
severity: 4
sfmea_d: 5
sfmea_o: 6
sfmea_s: 8
situation_id: "SIT_HZ_VKA_CYP2C9"
tier_fixed: ""
---
# Situation: Warfarin + CYP2C9 inhibitor (fluconazole/amiodarone/SMX)
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-vka-cyp2c9]]
- `MITIGATED_BY` -> [[control-advisory]]
- `MITIGATED_BY` -> [[control-hard-stop]]
- `MITIGATED_BY` -> [[control-manual-lab-hold]]
- `MITIGATED_BY` -> [[control-stale-hold]]
- `MITIGATED_BY` -> [[control-unit-interlock]]
- `REQUIRES_LAB` -> [[lab-6301-6]]

## Incoming
- [[hazard-vka-cyp2c9]] -`LEADS_TO`->
