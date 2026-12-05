---
type: Visit
as_of: "2026-12-01T12:00:00+00:00"
name: "s2-clean"
nid: "visit-s2-clean"
setting: "inpatient-ward"
visit_id: "s2-clean"
---
# s2-clean
*Visit* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `HAS_LAB` -> [[lab-s2-clean-2823-3]]
- `HAS_LAB` -> [[lab-s2-clean-33914-3]]
- `HELD_AS` -> [[hold-HOLD-s2-clean]]
- `ORDERED` {"order_id": "s2-clean-o0"} -> [[drug-lisinopril]]
- `ORDERED` {"order_id": "s2-clean-o1"} -> [[drug-spironolactone]]
- `ORDERED` {"order_id": "s2-clean-o2"} -> [[drug-ibuprofen]]

## Incoming
- [[patient-pt-s2-clean]] -`HAS_VISIT`->
