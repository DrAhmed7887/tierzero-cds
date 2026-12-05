"""Ward scenarios and fault injection (shared by the web export, CLI and tests)."""
from __future__ import annotations

import copy
from datetime import datetime, timedelta

from . import AS_OF
from . import ontology as O
from .models import AllergyRecord, LabObservation, MedicationOrder, PatientContext

U = {k: v["unit"] for k, v in O.LABS.items()}


def lab(loinc, value, age_h=2.0, unit=None):
    return {"loinc": loinc, "value": value, "unit": unit or U[loinc], "age_hours": age_h}


SCENARIOS = [
    dict(id="s1", title="Context-safe anti-fatigue downgrade", age_years=68,
         blurb="Lisinopril + spironolactone, fresh K+ 4.1 mmol/L and eGFR 78: a flat pairwise rule pops up; TierZero logs a passive note.",
         drugs=["lisinopril", "spironolactone"], labs=[lab(O.K, 4.1), lab(O.EGFR, 78)], allergies=[]),
    dict(id="s2", title="Acute triple-whammy hyperkalaemia hard-stop", age_years=74,
         blurb="Lisinopril + spironolactone + ibuprofen with K+ 5.6 mmol/L and eGFR 41.",
         drugs=["lisinopril", "spironolactone", "ibuprofen"], labs=[lab(O.K, 5.6, 3), lab(O.EGFR, 41, 3)], allergies=[]),
    dict(id="s3", title="Severe penicillin anaphylaxis cross-reactivity", age_years=45,
         blurb="Documented severe penicillin anaphylaxis; amoxicillin and cephalexin ordered.",
         drugs=["amoxicillin", "cephalexin"], labs=[], allergies=[dict(class_id="CLS_PENICILLINS", severity="severe")]),
    dict(id="s4", title="Dual DOAC duplicate therapy + low eGFR", age_years=79,
         blurb="Dabigatran + rivaroxaban ordered together; eGFR 24.",
         drugs=["dabigatran", "rivaroxaban"], labs=[lab(O.EGFR, 24, 4)], allergies=[]),
    dict(id="s5", title="Metformin + severe CKD (eGFR 22)", age_years=66,
         blurb="Metformin ordered with eGFR 22 mL/min/1.73m2 (label: contraindicated below 30).",
         drugs=["metformin"], labs=[lab(O.EGFR, 22, 5)], allergies=[]),
    dict(id="s6", title="Opioid + benzodiazepine respiratory depression", age_years=52,
         blurb="Oxycodone + diazepam ordered together (FDA boxed warning).",
         drugs=["oxycodone", "diazepam"], labs=[], allergies=[]),
]
FAULTS = {"stale": "STALE_LAB", "unit": "UNIT_MISMATCH", "missing": "MISSING_LAB"}


def inject_fault(spec: dict, kind: str):
    """Return (new_spec, effective). kind in clean|stale|unit|missing. Only labs on the path matter."""
    s = copy.deepcopy(spec)
    if kind == "clean" or not s["labs"]:
        return s, kind == "clean"
    if kind == "stale":
        for l in s["labs"]:
            l["age_hours"] = 31.0
    elif kind == "unit":
        s["labs"][0]["unit"] = "mg/dL"
    elif kind == "missing":
        s["labs"] = s["labs"][1:]
    return s, True


def build_context(visit_id: str, spec: dict, as_of: str = AS_OF) -> PatientContext:
    t = datetime.fromisoformat(as_of)
    labs = [LabObservation(l["loinc"], l["value"], l["unit"], (t - timedelta(hours=l["age_hours"])).isoformat(),
                           O.LABS[l["loinc"]]["analyte"]) for l in spec.get("labs", [])]
    return PatientContext(f"pt-{visit_id}", visit_id, spec["age_years"], as_of,
                          [MedicationOrder(O.DRUG_BY_NAME[d]) for d in spec["drugs"]], labs,
                          [AllergyRecord(a["class_id"], a.get("severity", "severe"), a.get("reaction", "anaphylaxis")) for a in spec.get("allergies", [])])
