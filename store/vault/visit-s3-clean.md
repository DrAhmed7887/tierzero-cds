---
type: Visit
as_of: "2026-12-01T12:00:00+00:00"
name: "s3-clean"
nid: "visit-s3-clean"
setting: "inpatient-ward"
visit_id: "s3-clean"
---
# s3-clean
*Visit* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `HAS_ALLERGY` -> [[allergy-s3-clean-a0]]
- `HELD_AS` -> [[hold-HOLD-s3-clean]]
- `ORDERED` {"order_id": "s3-clean-o0"} -> [[drug-amoxicillin]]
- `ORDERED` {"order_id": "s3-clean-o1"} -> [[drug-cephalexin]]

## Incoming
- [[patient-pt-s3-clean]] -`HAS_VISIT`->
