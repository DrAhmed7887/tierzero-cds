---
type: Visit
as_of: "2026-12-01T12:00:00+00:00"
name: "s4-unit"
nid: "visit-s4-unit"
setting: "inpatient-ward"
visit_id: "s4-unit"
---
# s4-unit
*Visit* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `HAS_LAB` -> [[lab-s4-unit-33914-3]]
- `HELD_AS` -> [[hold-HOLD-s4-unit]]
- `ORDERED` {"order_id": "s4-unit-o0"} -> [[drug-dabigatran]]
- `ORDERED` {"order_id": "s4-unit-o1"} -> [[drug-rivaroxaban]]

## Incoming
- [[patient-pt-s4-unit]] -`HAS_VISIT`->
