---
type: Visit
as_of: "2026-12-01T12:00:00+00:00"
name: "s3-missing"
nid: "visit-s3-missing"
setting: "inpatient-ward"
visit_id: "s3-missing"
---
# s3-missing
*Visit* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `HAS_ALLERGY` -> [[allergy-s3-missing-a0]]
- `HELD_AS` -> [[hold-HOLD-s3-missing]]
- `ORDERED` {"order_id": "s3-missing-o0"} -> [[drug-amoxicillin]]
- `ORDERED` {"order_id": "s3-missing-o1"} -> [[drug-cephalexin]]

## Incoming
- [[patient-pt-s3-missing]] -`HAS_VISIT`->
