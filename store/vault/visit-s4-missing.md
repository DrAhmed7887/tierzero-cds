---
type: Visit
as_of: "2026-12-01T12:00:00+00:00"
name: "s4-missing"
nid: "visit-s4-missing"
setting: "inpatient-ward"
visit_id: "s4-missing"
---
# s4-missing
*Visit* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `HELD_AS` -> [[hold-HOLD-s4-missing]]
- `ORDERED` {"order_id": "s4-missing-o0"} -> [[drug-dabigatran]]
- `ORDERED` {"order_id": "s4-missing-o1"} -> [[drug-rivaroxaban]]

## Incoming
- [[patient-pt-s4-missing]] -`HAS_VISIT`->
