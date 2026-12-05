---
type: Visit
as_of: "2026-12-01T12:00:00+00:00"
name: "s2-unit"
nid: "visit-s2-unit"
setting: "inpatient-ward"
visit_id: "s2-unit"
---
# s2-unit
*Visit* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `HAS_LAB` -> [[lab-s2-unit-2823-3]]
- `HAS_LAB` -> [[lab-s2-unit-33914-3]]
- `HELD_AS` -> [[hold-HOLD-s2-unit]]
- `ORDERED` {"order_id": "s2-unit-o0"} -> [[drug-lisinopril]]
- `ORDERED` {"order_id": "s2-unit-o1"} -> [[drug-spironolactone]]
- `ORDERED` {"order_id": "s2-unit-o2"} -> [[drug-ibuprofen]]

## Incoming
- [[patient-pt-s2-unit]] -`HAS_VISIT`->
