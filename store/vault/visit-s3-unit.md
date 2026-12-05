---
type: Visit
as_of: "2026-12-01T12:00:00+00:00"
name: "s3-unit"
nid: "visit-s3-unit"
setting: "inpatient-ward"
visit_id: "s3-unit"
---
# s3-unit
*Visit* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `HAS_ALLERGY` -> [[allergy-s3-unit-a0]]
- `HELD_AS` -> [[hold-HOLD-s3-unit]]
- `ORDERED` {"order_id": "s3-unit-o0"} -> [[drug-amoxicillin]]
- `ORDERED` {"order_id": "s3-unit-o1"} -> [[drug-cephalexin]]

## Incoming
- [[patient-pt-s3-unit]] -`HAS_VISIT`->
