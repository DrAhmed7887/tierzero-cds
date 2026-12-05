---
type: DrugClass
concept_id: "CLS_PENICILLINS"
label: "Penicillins"
name: "Penicillins"
nid: "class-penicillins"
system: "RxNorm-style curated class"
---
# Penicillins
*DrugClass* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CROSS_REACTS` {"level": "low"} -> [[class-cephalosporin]]
- `IS_A` -> [[class-betalactam]]

## Incoming
- [[allergy-s3-clean-a0]] -`TO_CLASS`->
- [[allergy-s3-missing-a0]] -`TO_CLASS`->
- [[allergy-s3-stale-a0]] -`TO_CLASS`->
- [[allergy-s3-unit-a0]] -`TO_CLASS`->
- [[class-aminopen]] -`IS_A`->
- [[class-antipseudo-pen]] -`IS_A`->
