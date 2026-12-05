---
type: Visit
as_of: "2026-12-01T12:00:00+00:00"
name: "s1-unit"
nid: "visit-s1-unit"
setting: "inpatient-ward"
visit_id: "s1-unit"
---
# s1-unit
*Visit* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `HAS_LAB` -> [[lab-s1-unit-2823-3]]
- `HAS_LAB` -> [[lab-s1-unit-33914-3]]
- `HELD_AS` -> [[hold-HOLD-s1-unit]]
- `ORDERED` {"order_id": "s1-unit-o0"} -> [[drug-lisinopril]]
- `ORDERED` {"order_id": "s1-unit-o1"} -> [[drug-spironolactone]]

## Incoming
- [[patient-pt-s1-unit]] -`HAS_VISIT`->
