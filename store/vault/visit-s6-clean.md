---
type: Visit
as_of: "2026-12-01T12:00:00+00:00"
name: "s6-clean"
nid: "visit-s6-clean"
setting: "inpatient-ward"
visit_id: "s6-clean"
---
# s6-clean
*Visit* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `HELD_AS` -> [[hold-HOLD-s6-clean]]
- `ORDERED` {"order_id": "s6-clean-o0"} -> [[drug-oxycodone]]
- `ORDERED` {"order_id": "s6-clean-o1"} -> [[drug-diazepam]]

## Incoming
- [[patient-pt-s6-clean]] -`HAS_VISIT`->
