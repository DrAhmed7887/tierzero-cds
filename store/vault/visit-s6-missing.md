---
type: Visit
as_of: "2026-12-01T12:00:00+00:00"
name: "s6-missing"
nid: "visit-s6-missing"
setting: "inpatient-ward"
visit_id: "s6-missing"
---
# s6-missing
*Visit* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `HELD_AS` -> [[hold-HOLD-s6-missing]]
- `ORDERED` {"order_id": "s6-missing-o0"} -> [[drug-oxycodone]]
- `ORDERED` {"order_id": "s6-missing-o1"} -> [[drug-diazepam]]

## Incoming
- [[patient-pt-s6-missing]] -`HAS_VISIT`->
