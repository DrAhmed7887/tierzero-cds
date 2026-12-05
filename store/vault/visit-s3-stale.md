---
type: Visit
as_of: "2026-12-01T12:00:00+00:00"
name: "s3-stale"
nid: "visit-s3-stale"
setting: "inpatient-ward"
visit_id: "s3-stale"
---
# s3-stale
*Visit* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `HAS_ALLERGY` -> [[allergy-s3-stale-a0]]
- `HELD_AS` -> [[hold-HOLD-s3-stale]]
- `ORDERED` {"order_id": "s3-stale-o0"} -> [[drug-amoxicillin]]
- `ORDERED` {"order_id": "s3-stale-o1"} -> [[drug-cephalexin]]

## Incoming
- [[patient-pt-s3-stale]] -`HAS_VISIT`->
