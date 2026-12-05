"""Relate by Neo4j (relate-db) core: persistent .rl store, ontology seeding, Cypher traversals,
encounter recording, append-only hash-chained override audit, Markdown vault export."""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import relate

from . import ontology as O
from .models import AllergyRecord, LabObservation, MedicationOrder, PatientContext

GENESIS = "0" * 64

# ---- Cypher shown verbatim in the UI and CLAIMS.md -------------------------------------------
CY_ROLES = (
    "MATCH p = (v:Visit {visit_id:$vid})-[:ORDERED]->(d:Drug)-[:IS_A*1..4]->(c:DrugClass)<-[t:TRIGGERS]-(h:Hazard) "
    "WHERE h.mode IN ['roles','single'] "
    "RETURN h.hazard_id AS hazard_id, h.n_roles AS n_roles, t.role AS role, d.rxnorm_id AS drug_id, "
    "c.concept_id AS class_id, [n IN nodes(p) | n.nid] AS path, [r IN relationships(p) | type(r)] AS rels"
)
CY_DUP = (
    "MATCH (v:Visit {visit_id:$vid})-[:ORDERED]->(d1:Drug)-[:IS_A*1..4]->(c:DrugClass) "
    "MATCH (v)-[:ORDERED]->(d2:Drug)-[:IS_A*1..4]->(c) "  # separate MATCH: paths may share IS_A edges
    "WHERE d1.rxnorm_id < d2.rxnorm_id "
    "MATCH (c)<-[t:TRIGGERS]-(h:Hazard) WHERE h.mode IN ['duplicate','count'] "
    "RETURN h.hazard_id AS hazard_id, d1.rxnorm_id AS d1, d2.rxnorm_id AS d2, c.concept_id AS class_id"
)
CY_ALLERGY_DIRECT = (
    "MATCH (v:Visit {visit_id:$vid})-[:HAS_ALLERGY]->(a:Allergy)-[:TO_CLASS]->(ac:DrugClass) "
    "MATCH p = (v)-[:ORDERED]->(d:Drug)-[:IS_A*1..4]->(ac) "
    "RETURN a.allergy_id AS allergy_id, a.severity AS severity, a.nid AS allergy_nid, ac.concept_id AS class_id, "
    "d.rxnorm_id AS drug_id, [n IN nodes(p) | n.nid] AS path"
)
CY_ALLERGY_CROSS = (
    "MATCH (v:Visit {visit_id:$vid})-[:HAS_ALLERGY]->(a:Allergy)-[:TO_CLASS]->(ac:DrugClass)"
    "-[x:CROSS_REACTS]->(xc:DrugClass) "
    "MATCH p = (v)-[:ORDERED]->(d:Drug)-[:IS_A*1..4]->(xc) "
    "RETURN a.allergy_id AS allergy_id, a.severity AS severity, a.nid AS allergy_nid, ac.concept_id AS allergen_class, "
    "xc.concept_id AS class_id, x.level AS level, d.rxnorm_id AS drug_id, [n IN nodes(p) | n.nid] AS path"
)
CY_SITUATION = (
    "MATCH (h:Hazard {hazard_id:$hid})-[:LEADS_TO]->(hs:HazardousSituation)-[:CAUSES]->(hm:Harm) "
    "RETURN properties(h) AS h, properties(hs) AS hs, properties(hm) AS hm"
)
CY_CONTROL = (
    "MATCH (hs:HazardousSituation {situation_id:$sid})-[:MITIGATED_BY]->(cm:ControlMeasure {tier:$tier}) "
    "RETURN properties(cm) AS cm"
)


def audit_hash(seq, kind, hold_id, pharmacist_id, action, rationale, ts, target_seq, prev_hash) -> str:
    """Canonical pipe-joined SHA-256 (the browser demo re-implements exactly this)."""
    raw = "|".join(str(x) for x in (seq, kind, hold_id, pharmacist_id, action, rationale, ts, target_seq, prev_hash))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


class TierZeroGraphStore:
    def __init__(self, path: str = ":memory:", read_only: bool = False):
        """Open (or create) a Relate store.

        read_only=True opens an existing ``.rl`` file without write access: no directory is created, the
        ontology is never seeded, and closing the store leaves the file bytes untouched on disk.
        """
        path = str(path)
        if read_only and path != ":memory:" and not Path(path).exists():
            raise FileNotFoundError(f"Relate store not found: {path}")
        if path != ":memory:" and not read_only:
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        self.read_only = read_only
        self.db = relate.connect(self.path, read_only=read_only)
        if not read_only and not self.is_seeded():
            self.seed_ontology()

    # ------------------------------------------------------------------ plumbing
    def q(self, cypher: str, params: dict | None = None) -> list[dict]:
        return [dict(r) for r in self.db.execute(cypher, params or {})]

    def close(self):
        if not self.db.closed:
            self.db.close()

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()

    # ------------------------------------------------------------------ ontology
    def is_seeded(self) -> bool:
        return self.q("MATCH (d:Drug) RETURN count(d) AS n")[0]["n"] > 0

    def seed_ontology(self):
        q = self.q
        for loinc, lab in O.LABS.items():
            q("CREATE (:LabTest {nid:$nid, name:$n, loinc_code:$l, analyte:$n, unit:$u})",
              {"nid": f"lab-{loinc}", "n": lab["analyte"], "l": loinc, "u": lab["unit"]})
        for cid, (label, _parents) in O.CLASSES.items():
            q("CREATE (:DrugClass {nid:$nid, name:$label, concept_id:$cid, system:'RxNorm-style curated class', label:$label})",
              {"nid": f"class-{O.slug(cid)}", "cid": cid, "label": label})
        for cid, (_l, parents) in O.CLASSES.items():
            for p in parents:
                q("MATCH (a:DrugClass {concept_id:$a}), (b:DrugClass {concept_id:$b}) CREATE (a)-[:IS_A]->(b)", {"a": cid, "b": p})
        for rxn, name, parents in O.DRUGS:
            q("CREATE (:Drug {nid:$nid, name:$n, rxnorm_id:$r, generic_name:$n})", {"nid": f"drug-{name.replace(' ', '-')}", "r": rxn, "n": name})
            for p in parents:
                q("MATCH (d:Drug {rxnorm_id:$r}), (c:DrugClass {concept_id:$c}) CREATE (d)-[:IS_A]->(c)", {"r": rxn, "c": p})
        for a, b, level in O.CROSS_REACTS:
            q("MATCH (x:DrugClass {concept_id:$a}), (y:DrugClass {concept_id:$b}) CREATE (x)-[:CROSS_REACTS {level:$l}]->(y)",
              {"a": a, "b": b, "l": level})
        for cm, (tier, action, hold) in O.CONTROLS.items():
            q("CREATE (:ControlMeasure {nid:$nid, name:$cm, control_id:$cm, tier:$t, action_type:$a, enforces_hold:$h})",
              {"nid": f"control-{O.slug(cm.replace('CM_', 'cls_'))}", "cm": cm, "t": tier, "a": action, "h": hold})
        for hz in O.HAZARDS:
            self._seed_hazard(hz)

    def _seed_hazard(self, hz: dict):
        q = self.q
        hid = hz["hazard_id"]
        sid, hmid = f"SIT_{hid}", f"HM_{hid}"
        q("CREATE (:Hazard {nid:$nid, name:$title, hazard_id:$hid, title:$title, domain:$dom, mode:$mode, n_roles:$nr, age_min:$age, evidence:$ev})",
          {"nid": f"hazard-{O.slug(hid)}", "hid": hid, "title": hz["title"], "dom": hz["domain"], "mode": hz["mode"],
           "nr": len(hz["roles"]), "age": hz["age_min"], "ev": hz["evidence"]})
        s, o, d = hz["sfmea"]
        q("CREATE (:HazardousSituation {nid:$nid, name:$name, situation_id:$sid, severity:$sev, p1_prob:$p1, p1_safe:$p1s, p2_prob:$p2, "
          "sfmea_s:$s, sfmea_o:$o, sfmea_d:$d, tier_fixed:$fixed, p1_rule:$p1r, safe_rule:$sr, req_labs:$labs})",
          {"nid": f"situation-{O.slug(hid)}", "name": f"Situation: {hz['title']}", "sid": sid, "sev": hz["severity"], "p1": hz["p1"],
           "p1s": hz["p1_safe"], "p2": hz["p2"], "s": s, "o": o, "d": d, "fixed": hz["tier_fixed"] or "",
           "p1r": json.dumps(hz["p1_rule"]), "sr": json.dumps(hz["safe_rule"]), "labs": json.dumps(hz["labs"])})
        q("CREATE (:Harm {nid:$nid, name:$out, harm_id:$hm, outcome:$out, severity_score:$sev})",
          {"nid": f"harm-{O.slug(hid)}", "hm": hmid, "out": hz["harm"], "sev": hz["severity"]})
        q("MATCH (h:Hazard {hazard_id:$hid}), (hs:HazardousSituation {situation_id:$sid}), (hm:Harm {harm_id:$hm}) "
          "CREATE (h)-[:LEADS_TO]->(hs), (hs)-[:CAUSES]->(hm)", {"hid": hid, "sid": sid, "hm": hmid})
        for role, cls in hz["roles"].items():
            q("MATCH (h:Hazard {hazard_id:$hid}), (c:DrugClass {concept_id:$c}) CREATE (h)-[:TRIGGERS {role:$r}]->(c)",
              {"hid": hid, "c": cls, "r": role})
        controls = ["CM_HARD_STOP", "CM_ADVISORY"] if hz["domain"] != "lab_integrity" else ["CM_HARD_STOP"]
        if hz["labs"]:
            controls += ["CM_UNIT_INTERLOCK", "CM_STALE_HOLD", "CM_MANUAL_LAB_HOLD"]
        if hz["safe_rule"]:
            controls.append("CM_PASSIVE")
        if hz["domain"] == "lab_integrity":
            controls = {"HZ_LAB_UNIT": ["CM_UNIT_INTERLOCK"], "HZ_LAB_STALE": ["CM_STALE_HOLD"], "HZ_LAB_MISSING": ["CM_MANUAL_LAB_HOLD"]}[hid]
        for cm in controls:
            q("MATCH (hs:HazardousSituation {situation_id:$sid}), (c:ControlMeasure {control_id:$cm}) CREATE (hs)-[:MITIGATED_BY]->(c)",
              {"sid": sid, "cm": cm})
        for loinc in hz["labs"]:
            q("MATCH (hs:HazardousSituation {situation_id:$sid}), (l:LabTest {loinc_code:$l}) CREATE (hs)-[:REQUIRES_LAB]->(l)",
              {"sid": sid, "l": loinc})

    # ------------------------------------------------------------------ encounters
    def record_encounter(self, ctx: PatientContext):
        q = self.q
        q("CREATE (:Patient {nid:$nid, name:$pid, patient_id:$pid, age_years:$age})",
          {"nid": f"patient-{ctx.patient_id}", "pid": ctx.patient_id, "age": ctx.age_years})
        q("MATCH (p:Patient {patient_id:$pid}) CREATE (p)-[:HAS_VISIT]->(:Visit {nid:$nid, name:$vid, visit_id:$vid, setting:'inpatient-ward', as_of:$as_of})",
          {"pid": ctx.patient_id, "nid": f"visit-{ctx.visit_id}", "vid": ctx.visit_id, "as_of": ctx.as_of})
        for i, o in enumerate(ctx.orders):
            q("MATCH (v:Visit {visit_id:$vid}), (d:Drug {rxnorm_id:$r}) CREATE (v)-[:ORDERED {order_id:$oid}]->(d)",
              {"vid": ctx.visit_id, "r": o.rxnorm_id, "oid": o.order_id or f"{ctx.visit_id}-o{i}"})
        for lab in ctx.labs:
            q("MATCH (v:Visit {visit_id:$vid}) CREATE (v)-[:HAS_LAB]->(:LabObservation {nid:$nid, name:$an, loinc_code:$l, analyte:$an, value:$val, unit:$u, measured_at:$at})",
              {"vid": ctx.visit_id, "nid": f"lab-{ctx.visit_id}-{lab.loinc_code}", "l": lab.loinc_code,
               "an": lab.analyte or O.LABS.get(lab.loinc_code, {}).get("analyte", lab.loinc_code),
               "val": float(lab.value), "u": lab.unit, "at": lab.measured_at})
        for j, al in enumerate(ctx.allergies):
            aid = al.allergy_id or f"{ctx.visit_id}-a{j}"
            q("MATCH (v:Visit {visit_id:$vid}), (c:DrugClass {concept_id:$c}) "
              "CREATE (v)-[:HAS_ALLERGY]->(a:Allergy {nid:$nid, name:$nm, allergy_id:$aid, severity:$sev, reaction:$rx}), (a)-[:TO_CLASS]->(c)",
              {"vid": ctx.visit_id, "c": al.class_id, "nid": f"allergy-{aid}", "nm": f"Allergy to {al.class_id}", "aid": aid,
               "sev": al.severity, "rx": al.reaction})

    def load_context(self, visit_id: str) -> PatientContext:
        r = self.q("MATCH (p:Patient)-[:HAS_VISIT]->(v:Visit {visit_id:$vid}) RETURN p.patient_id AS pid, p.age_years AS age, v.as_of AS as_of",
                   {"vid": visit_id})
        if not r:
            raise KeyError(f"unknown visit {visit_id}")
        ctx = PatientContext(r[0]["pid"], visit_id, r[0]["age"], r[0]["as_of"])
        ctx.orders = [MedicationOrder(x["r"], x["oid"]) for x in self.q(
            "MATCH (v:Visit {visit_id:$vid})-[o:ORDERED]->(d:Drug) RETURN d.rxnorm_id AS r, o.order_id AS oid ORDER BY oid", {"vid": visit_id})]
        ctx.labs = [LabObservation(x["l"], x["val"], x["u"], x["at"], x["an"]) for x in self.q(
            "MATCH (v:Visit {visit_id:$vid})-[:HAS_LAB]->(l:LabObservation) RETURN l.loinc_code AS l, l.value AS val, l.unit AS u, l.measured_at AS at, l.analyte AS an ORDER BY l",
            {"vid": visit_id})]
        ctx.allergies = [AllergyRecord(x["c"], x["s"], x["rx"], x["aid"]) for x in self.q(
            "MATCH (v:Visit {visit_id:$vid})-[:HAS_ALLERGY]->(a:Allergy)-[:TO_CLASS]->(c:DrugClass) RETURN c.concept_id AS c, a.severity AS s, a.reaction AS rx, a.allergy_id AS aid ORDER BY aid",
            {"vid": visit_id})]
        return ctx

    # ------------------------------------------------------------------ traversals
    def role_candidates(self, vid): return self.q(CY_ROLES, {"vid": vid})
    def dup_candidates(self, vid): return self.q(CY_DUP, {"vid": vid})
    def allergy_direct(self, vid): return self.q(CY_ALLERGY_DIRECT, {"vid": vid})
    def allergy_cross(self, vid): return self.q(CY_ALLERGY_CROSS, {"vid": vid})

    def situation(self, hazard_id):
        r = self.q(CY_SITUATION, {"hid": hazard_id})
        return r[0] if r else None

    def control(self, situation_id, tier):
        r = self.q(CY_CONTROL, {"sid": situation_id, "tier": tier})
        return r[0]["cm"] if r else None

    def node_props(self, nids):
        rows = self.q("MATCH (n) WHERE n.nid IN $ids RETURN n.nid AS nid, labels(n)[0] AS label, properties(n) AS props", {"ids": list(nids)})
        return {r["nid"]: {"id": r["nid"], "label": r["label"], "name": r["props"].get("name", r["nid"]), "props": r["props"]} for r in rows}

    def counts(self) -> dict:
        out = {}
        for lbl in ["Drug", "DrugClass", "Hazard", "HazardousSituation", "Harm", "ControlMeasure", "LabTest",
                    "Patient", "Visit", "LabObservation", "Allergy", "Hold", "OverrideDecision"]:
            out[lbl] = self.q(f"MATCH (n:{lbl}) RETURN count(n) AS n")[0]["n"]
        out["IS_A"] = self.q("MATCH ()-[r:IS_A]->() RETURN count(r) AS n")[0]["n"]
        out["relationships"] = self.q("MATCH ()-[r]->() RETURN count(r) AS n")[0]["n"]
        return out

    # ------------------------------------------------------------------ holds + audit
    def open_hold(self, hold_id: str, visit_id: str, reasons: list, ts: str):
        if self.q("MATCH (h:Hold {hold_id:$h}) RETURN count(h) AS n", {"h": hold_id})[0]["n"]:
            return
        self.q("MATCH (v:Visit {visit_id:$vid}) CREATE (v)-[:HELD_AS]->(:Hold {nid:$nid, name:$h, hold_id:$h, visit_id:$vid, reasons:$r, opened_at:$ts})",
               {"vid": visit_id, "nid": f"hold-{hold_id}", "h": hold_id, "r": json.dumps(reasons), "ts": ts})

    def hold_exists(self, hold_id) -> bool:
        return bool(self.q("MATCH (h:Hold {hold_id:$h}) RETURN count(h) AS n", {"h": hold_id})[0]["n"])

    def open_holds(self) -> list:
        return [r["h"] for r in self.q("MATCH (h:Hold) RETURN h.hold_id AS h ORDER BY h")]

    def audit_entries(self, hold_id: str | None = None) -> list[dict]:
        cy = ("MATCH (o:OverrideDecision) RETURN o.seq AS seq, o.kind AS kind, o.hold_id AS hold_id, o.pharmacist_id AS pharmacist_id, "
              "o.action AS action, o.rationale AS rationale, o.ts AS ts, o.target_seq AS target_seq, o.prev_hash AS prev_hash, o.hash AS hash ORDER BY seq")
        rows = self.q(cy)
        return [r for r in rows if hold_id is None or r["hold_id"] == hold_id]

    def append_audit(self, kind, hold_id, pharmacist_id, action, rationale, ts, target_seq=-1) -> dict:
        rows = self.audit_entries()
        seq = len(rows)
        prev = rows[-1]["hash"] if rows else GENESIS
        h = audit_hash(seq, kind, hold_id, pharmacist_id, action, rationale, ts, target_seq, prev)
        self.q("MATCH (hd:Hold {hold_id:$hid}) CREATE (hd)-[:DECIDED]->(:OverrideDecision {nid:$nid, name:$nm, seq:$seq, kind:$kind, hold_id:$hid, "
               "pharmacist_id:$ph, action:$act, rationale:$rat, ts:$ts, target_seq:$tg, prev_hash:$prev, hash:$h})",
               {"hid": hold_id, "nid": f"audit-{seq}", "nm": f"{kind} #{seq}", "seq": seq, "kind": kind, "ph": pharmacist_id,
                "act": action, "rat": rationale, "ts": ts, "tg": target_seq, "prev": prev, "h": h})
        return dict(seq=seq, kind=kind, hold_id=hold_id, pharmacist_id=pharmacist_id, action=action, rationale=rationale,
                    ts=ts, target_seq=target_seq, prev_hash=prev, hash=h)

    def verify_audit_chain(self) -> bool:
        prev = GENESIS
        for i, e in enumerate(self.audit_entries()):
            if e["seq"] != i or e["prev_hash"] != prev:
                return False
            if audit_hash(e["seq"], e["kind"], e["hold_id"], e["pharmacist_id"], e["action"], e["rationale"], e["ts"], e["target_seq"], prev) != e["hash"]:
                return False
            prev = e["hash"]
        return True

    # ------------------------------------------------------------------ vault export
    def export_vault(self, out_dir) -> int:
        out = Path(out_dir)
        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)
        nodes = self.q("MATCH (n) WHERE n.nid IS NOT NULL RETURN labels(n)[0] AS label, properties(n) AS props")
        edges = self.q("MATCH (a)-[r]->(b) WHERE a.nid IS NOT NULL AND b.nid IS NOT NULL RETURN a.nid AS s, type(r) AS t, b.nid AS d, properties(r) AS rp")
        outg, inc = {}, {}
        for e in edges:
            extra = " " + json.dumps(e["rp"], sort_keys=True) if e["rp"] else ""
            outg.setdefault(e["s"], []).append(f"- `{e['t']}`{extra} -> [[{e['d']}]]")
            inc.setdefault(e["d"], []).append(f"- [[{e['s']}]] -`{e['t']}`->")
        for n in sorted(nodes, key=lambda x: x["props"]["nid"]):
            p, nid = n["props"], n["props"]["nid"]
            fm = ["---", f"type: {n['label']}"] + [f"{k}: {json.dumps(v)}" for k, v in sorted(p.items())] + ["---"]
            body = [f"# {p.get('name', nid)}", f"*{n['label']}* exported from the live Relate store (`store/tierzero.rl`) by Cypher.", ""]
            if nid in outg:
                body += ["## Outgoing", *sorted(outg[nid]), ""]
            if nid in inc:
                body += ["## Incoming", *sorted(inc[nid]), ""]
            (out / f"{nid}.md").write_text("\n".join(fm + body), encoding="utf-8")
        return len(nodes)
