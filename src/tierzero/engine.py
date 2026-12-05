"""Deterministic medication-safety + anti-alert-fatigue evaluator over the Relate graph."""
from __future__ import annotations

import operator
import time
from datetime import datetime, timezone

from . import graph_store as G
from . import ontology as O
from .exceptions import (ClinicalSafetyError, MissingLabError, OverrideGateError, StaleLabCacheError,
                         UnitMismatchError)
from .models import AlertAssessment, EvaluationResult

P1, P2, PASSIVE, NONE = "PRIORITY_1_HARD_STOP", "PRIORITY_2_ADVISORY", "DOWNGRADED_PASSIVE_NOTE", "NO_ALERT"
RANK = {NONE: 0, PASSIVE: 1, P2: 2, P1: 3}
OPS = {"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge}
MAX_LAB_AGE_H = 24.0
MODEL_LAB_TIERS = {"UNIT_MISMATCH": "TIER_1_BLOCK_INVALID_UNIT", "STALE_LAB": "TIER_2_HARD_STOP_HOLD", "MISSING_LAB": "TIER_2_MANUAL_LAB_HOLD"}


def _parse(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def lab_age_hours(lab, as_of: str) -> float:
    return (_parse(as_of) - _parse(lab.measured_at)).total_seconds() / 3600.0


def validate_lab(labs_by_code: dict, loinc: str, as_of: str, max_age: float = MAX_LAB_AGE_H) -> float:
    """Fail closed. Raises a typed error; never imputes."""
    lab = labs_by_code.get(loinc)
    if lab is None or lab.value is None:
        raise MissingLabError(f"required lab {loinc} ({O.LABS[loinc]['analyte']}) is absent")
    unit = " ".join(str(lab.unit).strip().lower().split())
    if unit not in O.LABS[loinc]["aliases"]:
        raise UnitMismatchError(f"{loinc} reported in '{lab.unit}', expected {O.LABS[loinc]['unit']}")
    age = lab_age_hours(lab, as_of)
    if age > max_age:
        raise StaleLabCacheError(f"{loinc} is {age:.1f} h old (limit {max_age:.0f} h)")
    return float(lab.value)


def iso14971(sev: int, p1: float, p2: float) -> tuple:
    p = round(p1 * p2, 6)
    return p, round(sev * p, 6)


def rpn(s: int, o: int, d: int) -> int:
    return s * o * d


def _conds(rule, vals, mode):
    res = [OPS[op](vals[l], thr) for l, op, thr in rule if l in vals]
    return (any(res) if mode == "any" else (bool(rule) and len(res) == len(rule) and all(res)))


class TierZeroEngine:
    def __init__(self, store, enforce_lab_integrity: bool = True):
        self.store = store
        self.enforce = enforce_lab_integrity   # False = "context-only ablation" (imputes means, ignores unit/age)

    # ------------------------------------------------------------------ candidates
    def _candidates(self, vid, ctx):
        """Return {hazard_id: {drugs:set, nodes:list, edges:list, cypher:str, meta:{}}}."""
        found = {}
        by_h = {}
        for r in self.store.role_candidates(vid):
            by_h.setdefault(r["hazard_id"], []).append(r)
        for hid, rows in by_h.items():
            hz = O.HAZARD_BY_ID[hid]
            roles = {r["role"] for r in rows}
            if roles != set(hz["roles"]):
                continue
            if hz["age_min"] and ctx.age_years < hz["age_min"]:
                continue
            f = found.setdefault(hid, dict(drugs=set(), paths=[], cypher=G.CY_ROLES, meta={}))
            for r in rows:
                f["drugs"].add(r["drug_id"])
                f["paths"].append((r["path"], r["rels"]))
        pair_by_h = {}
        for r in self.store.dup_candidates(vid):
            pair_by_h.setdefault(r["hazard_id"], set()).update([r["d1"], r["d2"]])
        for hid, drugs in pair_by_h.items():
            found[hid] = dict(drugs=drugs, paths=[], cypher=G.CY_DUP, meta={"class": O.HAZARD_BY_ID[hid]["roles"]["A"]})
        sev_ok = lambda s: s == "severe"
        for r in self.store.allergy_direct(vid):
            if not sev_ok(r["severity"]) and r["severity"] != "mild":
                continue
            f = found.setdefault("HZ_ALLERGY_DIRECT", dict(drugs=set(), paths=[], cypher=G.CY_ALLERGY_DIRECT, meta={"severities": set(), "allergens": set()}))
            f["drugs"].add(r["drug_id"]); f["paths"].append((r["path"], None))
            f["meta"]["severities"].add(r["severity"]); f["meta"]["allergens"].add(r["class_id"]); f["meta"].setdefault("allergy_nids", set()).add(r["allergy_nid"])
        for r in self.store.allergy_cross(vid):
            if r["severity"] != "severe":
                continue  # mild allergies do not escalate through cross-reactivity
            hid = "HZ_ALLERGY_CROSS"
            f = found.setdefault(hid, dict(drugs=set(), paths=[], cypher=G.CY_ALLERGY_CROSS, meta={"levels": set(), "allergy_nids": set()}))
            f["drugs"].add(r["drug_id"]); f["paths"].append((r["path"], None))
            f["meta"]["levels"].add(r["level"]); f["meta"]["allergy_nids"].add(r["allergy_nid"])
        return found

    # ------------------------------------------------------------------ one hazard
    def _assess(self, hid, cand, ctx, labs_by) -> AlertAssessment:
        hz = O.HAZARD_BY_ID[hid]
        sit = self.store.situation(hid)
        hs, hm = sit["hs"], sit["hm"]
        fault, fault_msg, vals = None, "", {}
        for loinc in hz["labs"]:
            try:
                if self.enforce:
                    vals[loinc] = validate_lab(labs_by, loinc, ctx.as_of)
                else:  # ablation: blind mean imputation, no unit or age checks
                    lab = labs_by.get(loinc)
                    vals[loinc] = float(lab.value) if lab else O.LABS[loinc]["mean"]
            except ClinicalSafetyError as e:  # keep the highest-severity fault: unit > stale > missing
                order = ["UNIT_MISMATCH", "STALE_LAB", "MISSING_LAB"]
                if fault is None or order.index(e.fault) < order.index(fault):
                    fault, fault_msg = e.fault, f"{type(e).__name__}: {e}"
        safe = False
        if fault:
            prio, tier, why = P1, MODEL_LAB_TIERS[fault], f"Fail-closed: {fault_msg}. Automated downgrade forbidden."
        elif hs["tier_fixed"] == "P1":
            prio, tier, why = P1, "TIER_2_PROTECTIVE_HARD_STOP", "Fixed Priority-1 hazard (label/boxed-warning grade)."
        elif hs["tier_fixed"] == "P2":
            prio, tier, why = P2, "PRIORITY_2_ADVISORY", "Fixed Priority-2 advisory."
        else:
            if _conds(hz["p1_rule"], vals, "any"):
                prio, tier, why = P1, "TIER_2_PROTECTIVE_HARD_STOP", "Lab context crosses the Priority-1 threshold: " + _fmt(hz["p1_rule"], vals)
            elif hz["safe_rule"] and _conds(hz["safe_rule"], vals, "all"):
                safe = True
                p, risk = iso14971(hs["severity"], hs["p1_safe"], hs["p2_prob"])
                if risk < O.RISK_ACCEPT:
                    prio, tier, why = PASSIVE, "DOWNGRADED_PASSIVE_NOTE", f"Fresh in-range labs ({_fmt(hz['safe_rule'], vals)}); risk {risk:.4f} < {O.RISK_ACCEPT}: passive chart note."
                else:
                    prio, tier, why = P2, "PRIORITY_2_ADVISORY", "Safe context but residual risk above acceptance: advisory."
            else:
                prio, tier, why = P2, "PRIORITY_2_ADVISORY", "Borderline context: non-modal advisory with monitoring."
        # allergy tier overrides (severity of allergy + cross-reactivity level)
        if hid == "HZ_ALLERGY_DIRECT" and not fault:
            sev = cand["meta"]["severities"]
            prio, tier = (P1, "TIER_2_PROTECTIVE_HARD_STOP") if "severe" in sev else (P2, "PRIORITY_2_ADVISORY")
            why = f"Direct class match to {'severe' if 'severe' in sev else 'mild'} documented allergy."
        if hid == "HZ_ALLERGY_CROSS":
            hi = "high" in cand["meta"]["levels"]
            prio, tier = (P1, "TIER_2_PROTECTIVE_HARD_STOP") if hi else (P2, "PRIORITY_2_ADVISORY")
            why = f"Severe allergy with {'high' if hi else 'low'}-level class cross-reactivity edge."
        p1 = hs["p1_safe"] if safe else hs["p1_prob"]
        p, risk = iso14971(hs["severity"], p1, hs["p2_prob"])
        cm = self.store.control(hs["situation_id"], tier) or {}
        nodes, edges = self._trace(ctx, hid, cand, hs, hm, cm, labs_by)
        return AlertAssessment(
            hazard_id=hid, title=hz["title"], domain=hz["domain"], priority=prio, control_tier=tier, fault=fault,
            drugs=sorted(O.DRUG_NAME[d] for d in cand["drugs"]), iso_p1=p1, iso_p2=hs["p2_prob"], iso_p=p, iso_risk=risk,
            severity=hs["severity"], rpn=rpn(hs["sfmea_s"], hs["sfmea_o"], hs["sfmea_d"]), rationale=why,
            harm=hm["outcome"], control=cm.get("action_type", ""), evidence=sit["h"]["evidence"], nodes=nodes, edges=edges, cypher=cand["cypher"])

    def _trace(self, ctx, hid, cand, hs, hm, cm, labs_by):
        edges, nids = [], {f"patient-{ctx.patient_id}", f"visit-{ctx.visit_id}"}
        edges.append({"source": f"patient-{ctx.patient_id}", "rel": "HAS_VISIT", "target": f"visit-{ctx.visit_id}"})
        hnid = f"hazard-{O.slug(hid)}"
        if cand["paths"]:
            for path, rels in cand["paths"]:
                nids.update(path)
                if rels is None:  # allergy paths: visit -> drug -> ... -> class
                    pr = ["ORDERED"] + ["IS_A"] * (len(path) - 2)
                else:
                    pr = rels
                for i, rel in enumerate(pr):
                    a, b = path[i], path[i + 1]
                    edges.append({"source": b, "rel": rel, "target": a} if rel == "TRIGGERS" else {"source": a, "rel": rel, "target": b})
            for aid in cand["meta"].get("allergy_nids", ()):
                nids.add(aid); edges.append({"source": f"visit-{ctx.visit_id}", "rel": "HAS_ALLERGY", "target": aid})
            if hid.startswith("HZ_ALLERGY"):
                nids.add(hnid)
                for path, _ in cand["paths"]:
                    edges.append({"source": hnid, "rel": "FLAGS", "target": path[-1]})
        else:  # duplicate/count: build visit -> drug -> ... -> class <- drug path from the ontology
            cls = f"class-{O.slug(cand['meta']['class'])}"
            nids.update([cls, hnid]); edges.append({"source": hnid, "rel": "TRIGGERS", "target": cls})
            for rxn in cand["drugs"]:
                dn = f"drug-{O.DRUG_NAME[rxn].replace(' ', '-')}"
                nids.add(dn); edges.append({"source": f"visit-{ctx.visit_id}", "rel": "ORDERED", "target": dn})
                for c in self._chain(rxn, cand["meta"]["class"]):
                    nids.update([c[0], c[1]]); edges.append({"source": c[0], "rel": "IS_A", "target": c[1]})
        sid = f"situation-{O.slug(hid)}"
        nids.update([hnid, sid, f"harm-{O.slug(hid)}"])
        edges += [{"source": hnid, "rel": "LEADS_TO", "target": sid}, {"source": sid, "rel": "CAUSES", "target": f"harm-{O.slug(hid)}"}]
        for loinc in O.HAZARD_BY_ID[hid]["labs"]:
            if loinc in labs_by:
                ln = f"lab-{ctx.visit_id}-{loinc}"; nids.add(ln)
                edges += [{"source": f"visit-{ctx.visit_id}", "rel": "HAS_LAB", "target": ln}, {"source": sid, "rel": "REQUIRES_LAB", "target": ln}]
        if cm:
            cn = f"control-{O.slug(cm['control_id'].replace('CM_', 'cls_'))}"; nids.add(cn)
            edges.append({"source": sid, "rel": "MITIGATED_BY", "target": cn})
        props = self.store.node_props(nids)
        nodes = [props[n] for n in sorted(nids) if n in props]
        seen, ded = set(), []
        for e in edges:
            k = (e["source"], e["rel"], e["target"])
            if k not in seen and e["source"] in props and e["target"] in props:
                seen.add(k); ded.append(e)
        return nodes, ded

    @staticmethod
    def _chain(rxn, target_cls):
        """IS_A chain from a drug to target class using the curated hierarchy (display only)."""
        name = f"drug-{O.DRUG_NAME[rxn].replace(' ', '-')}"
        for c in (c for r, _n, cs in O.DRUGS if r == rxn for c in cs):
            stack = [(c, [(name, f"class-{O.slug(c)}")])]
            while stack:
                cur, pth = stack.pop()
                if cur == target_cls:
                    return pth
                for p in O.CLASSES[cur][1]:
                    stack.append((p, pth + [(f"class-{O.slug(cur)}", f"class-{O.slug(p)}")]))
        return []

    # ------------------------------------------------------------------ public
    def evaluate(self, visit_id: str, hold_queue=None) -> EvaluationResult:
        t0 = time.perf_counter()
        ctx = self.store.load_context(visit_id)
        labs_by = {l.loinc_code: l for l in ctx.labs}
        cands = self._candidates(visit_id, ctx)
        assess = [self._assess(h, c, ctx, labs_by) for h, c in sorted(cands.items())]
        assess.sort(key=lambda a: (-RANK[a.priority], a.hazard_id))
        final = max((a.priority for a in assess), key=lambda p: RANK[p], default=NONE)
        res = EvaluationResult(visit_id, final, assess)
        if hold_queue is not None and res.interruptive:
            res.hold_id = hold_queue.open_hold(res)
        res.latency_ms = (time.perf_counter() - t0) * 1000
        return res


def _fmt(rule, vals):
    return ", ".join(f"{O.LABS[l]['analyte']} {vals.get(l)} ({op}{thr})" for l, op, thr in rule if l in vals)


# =============================================================== HITL pharmacist override gate
class HoldQueue:
    ACTIONS = {"APPROVE_OVERRIDE", "REJECT_ORDER"}

    def __init__(self, store, clock=None):
        self.store = store
        self.clock = clock or (lambda: datetime.now(timezone.utc).isoformat(timespec="seconds"))

    def open_hold(self, result: EvaluationResult) -> str:
        hold_id = f"HOLD-{result.visit_id}"
        reasons = [f"{a.hazard_id}:{a.control_tier}" for a in result.assessments if a.priority == P1]
        self.store.open_hold(hold_id, result.visit_id, reasons, self.clock())
        return hold_id

    def _check(self, hold_id, pharmacist_id, text, what):
        if not self.store.hold_exists(hold_id):
            raise OverrideGateError(f"unknown hold {hold_id}")
        if not pharmacist_id or not str(pharmacist_id).strip():
            raise OverrideGateError("pharmacist_id is required")
        if len((text or "").strip()) < 12:
            raise OverrideGateError(f"{what} must be at least 12 characters")

    def submit_decision(self, hold_id, pharmacist_id, action, rationale) -> dict:
        if action not in self.ACTIONS:
            raise OverrideGateError(f"action must be one of {sorted(self.ACTIONS)}")
        self._check(hold_id, pharmacist_id, rationale, "rationale")
        if self.status(hold_id) != "PENDING":
            raise OverrideGateError("hold already decided; undo first")
        return self.store.append_audit("DECISION", hold_id, pharmacist_id.strip(), action, rationale.strip(), self.clock())

    def undo_decision(self, hold_id, pharmacist_id, reason) -> dict:
        self._check(hold_id, pharmacist_id, reason, "reason")
        eff = self._effective(hold_id)
        if not eff:
            raise OverrideGateError("nothing to undo")
        return self.store.append_audit("UNDO", hold_id, pharmacist_id.strip(), "UNDO", reason.strip(), self.clock(), target_seq=eff[-1]["seq"])

    def _effective(self, hold_id):
        eff = []
        for e in self.store.audit_entries(hold_id):
            if e["kind"] == "DECISION":
                eff.append(e)
            elif e["kind"] == "UNDO":
                eff = [x for x in eff if x["seq"] != e["target_seq"]]
        return eff

    def status(self, hold_id) -> str:
        eff = self._effective(hold_id)
        return {"APPROVE_OVERRIDE": "APPROVED_OVERRIDE", "REJECT_ORDER": "ORDER_REJECTED"}[eff[-1]["action"]] if eff else "PENDING"

    def order_finalizable(self, hold_id) -> bool:
        return self.status(hold_id) == "APPROVED_OVERRIDE"
