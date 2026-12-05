---
type: Visit
as_of: "2026-12-01T12:00:00+00:00"
name: "s6-unit"
nid: "visit-s6-unit"
setting: "inpatient-ward"
visit_id: "s6-unit"
---
# s6-unit
*Visit* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `HELD_AS` -> [[hold-HOLD-s6-unit]]
- `ORDERED` {"order_id": "s6-unit-o0"} -> [[drug-oxycodone]]
- `ORDERED` {"order_id": "s6-unit-o1"} -> [[drug-diazepam]]

## Incoming
- [[patient-pt-s6-unit]] -`HAS_VISIT`->
