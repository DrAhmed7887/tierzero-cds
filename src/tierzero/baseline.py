"""Flat pairwise DDI baseline: a static ingredient-pair table, every hit is an interruptive modal.
No lab context, no staleness/unit checks, no allergy list, no renal-dose rules, no age rules."""
from __future__ import annotations

import itertools
import time
from dataclasses import dataclass, field

from . import ontology as O


def _ancestors(cls):
    out, stack = {cls}, [cls]
    while stack:
        for p in O.CLASSES[stack.pop()][1]:
            if p not in out:
                out.add(p); stack.append(p)
    return out


def _drug_classes(rxn):
    s = set()
    for r, _n, cs in O.DRUGS:
        if r == rxn:
            for c in cs:
                s |= _ancestors(c)
    return s


@dataclass
class BaselineResult:
    alerts: list = field(default_factory=list)   # [(hazard_id, rxnorm_a, rxnorm_b)]
    latency_ms: float = 0.0

    @property
    def interruptive(self) -> bool:
        return bool(self.alerts)

    def hazard_ids(self):
        return sorted({a[0] for a in self.alerts})


class FlatPairwiseBaseline:
    """Generous baseline: its pair table is pre-flattened from the SAME ontology's drug-drug and
    duplicate hazards (3-way triple-whammy collapses to its pairs)."""

    def __init__(self):
        cls_of = {r: _drug_classes(r) for r, _, _ in O.DRUGS}
        self.pairs = {}
        for hz in O.HAZARDS:
            if hz["domain"] not in ("ddi", "duplicate") or hz["hazard_id"] == "HZ_TRIPLE_WHAMMY":
                continue
            roles = hz["roles"]
            for a, b in itertools.combinations(sorted(cls_of), 2):
                hit = False
                if hz["mode"] in ("duplicate", "count"):
                    c = roles["A"]
                    hit = c in cls_of[a] and c in cls_of[b]
                else:
                    ca, cb = roles["A"], roles["B"]
                    hit = (ca in cls_of[a] and cb in cls_of[b]) or (ca in cls_of[b] and cb in cls_of[a])
                if hit:
                    self.pairs.setdefault(frozenset((a, b)), []).append(hz["hazard_id"])

    def evaluate_drugs(self, rxnorm_ids) -> BaselineResult:
        t0 = time.perf_counter()
        res = BaselineResult()
        for a, b in itertools.combinations(sorted(set(rxnorm_ids)), 2):
            for hid in self.pairs.get(frozenset((a, b)), []):
                res.alerts.append((hid, a, b))
        res.latency_ms = (time.perf_counter() - t0) * 1000
        return res
