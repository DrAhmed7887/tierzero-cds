---
type: HazardousSituation
name: "Situation: Duplicate SSRI/SNRI therapy"
nid: "situation-dup-sero-ad"
p1_prob: 0.2
p1_rule: "[]"
p1_safe: 0.2
p2_prob: 0.25
req_labs: "[]"
safe_rule: "[]"
severity: 3
sfmea_d: 5
sfmea_o: 5
sfmea_s: 6
situation_id: "SIT_HZ_DUP_SERO_AD"
tier_fixed: "P2"
---
# Situation: Duplicate SSRI/SNRI therapy
*HazardousSituation* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CAUSES` -> [[harm-dup-sero-ad]]
- `MITIGATED_BY` -> [[control-advisory]]
- `MITIGATED_BY` -> [[control-hard-stop]]

## Incoming
- [[hazard-dup-sero-ad]] -`LEADS_TO`->
