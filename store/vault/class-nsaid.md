---
type: DrugClass
concept_id: "CLS_NSAID"
label: "NSAID"
name: "NSAID"
nid: "class-nsaid"
system: "RxNorm-style curated class"
---
# NSAID
*DrugClass* exported from the live Relate store (`store/tierzero.rl`) by Cypher.

## Outgoing
- `CROSS_REACTS` {"level": "high"} -> [[class-salicylate]]

## Incoming
- [[class-cox2]] -`IS_A`->
- [[class-nsaid-nonsel]] -`IS_A`->
- [[hazard-anticoag-nsaid]] -`TRIGGERS`->
- [[hazard-dup-nsaid]] -`TRIGGERS`->
- [[hazard-raas-nsaid]] -`TRIGGERS`->
- [[hazard-triple-whammy]] -`TRIGGERS`->
