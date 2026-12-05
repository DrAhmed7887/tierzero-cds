"""Deterministic generator for eval/vignettes.json (120 curated open-source test vignettes).
Gold labels are written here by hand from FDA labels / Beers / LOINC thresholds, NOT by running the engine."""
import itertools
import json
from pathlib import Path

K, EGFR, INR, QTC = "2823-3", "33914-3", "6301-6", "8634-8"
UNIT = {K: "mmol/L", EGFR: "mL/min/1.73m2", INR: "ratio", QTC: "ms"}
P1, P2, PASS, NONE = "PRIORITY_1_HARD_STOP", "PRIORITY_2_ADVISORY", "DOWNGRADED_PASSIVE_NOTE", "NO_ALERT"
T2 = "TIER_2_PROTECTIVE_HARD_STOP"
FAULT = {"STALE_LAB": "TIER_2_HARD_STOP_HOLD", "UNIT_MISMATCH": "TIER_1_BLOCK_INVALID_UNIT", "MISSING_LAB": "TIER_2_MANUAL_LAB_HOLD"}
V = []


def lab(c, v, age=3.0, unit=None):
    return {"loinc": c, "value": v, "unit": unit or UNIT[c], "age_hours": age}


def add(stratum, domain, drugs, labs, hazard, prio, basis, age=64, allergies=(), fault=None, tier=None):
    V.append(dict(id=f"V{len(V)+1:03d}", stratum=stratum, domain=domain, age_years=age, drugs=drugs, labs=labs,
                  allergies=list(allergies), basis=basis,
                  expected=dict(priority=prio, hazard=hazard, fault=fault,
                                control_tier=tier or (FAULT[fault] if fault else (T2 if prio == P1 else prio)))))


# ---------------------------------------------------------------- Priority-1 (45)
S = "priority1"
for d, l, a in [(["lisinopril", "spironolactone", "ibuprofen"], [lab(K, 5.6), lab(EGFR, 41)], 74),
                (["losartan", "eplerenone", "naproxen"], [lab(K, 4.8), lab(EGFR, 52)], 69),
                (["ramipril", "triamterene", "diclofenac"], [lab(K, 5.2, 6), lab(EGFR, 70, 6)], 77)]:
    add(S, "ddi", d, l, "HZ_TRIPLE_WHAMMY", P1, "RAAS + K-sparing + NSAID with K>=5.0 or eGFR<60 (FDA labels)", a)
for d, l, a in [(["enalapril", "spironolactone"], [lab(K, 5.9), lab(EGFR, 55)], 72),
                (["valsartan", "amiloride"], [lab(K, 4.4), lab(EGFR, 24)], 80),
                (["irbesartan", "eplerenone"], [lab(K, 5.1, 8), lab(EGFR, 48, 8)], 66)]:
    add(S, "ddi", d, l, "HZ_RAAS_KSP", P1, "RAAS + K-sparing diuretic with K>=5.0 or eGFR<30", a)
for d, l, a in [(["lisinopril", "ketorolac"], [lab(K, 5.2), lab(EGFR, 44)], 71), (["captopril", "naproxen"], [lab(K, 4.6), lab(EGFR, 27)], 83)]:
    add(S, "ddi", d, l, "HZ_RAAS_NSAID", P1, "ACEi/ARB + NSAID with K>=5.0 or eGFR<30", a)
add(S, "ddi", ["ramipril", "potassium chloride"], [lab(K, 5.4), lab(EGFR, 38)], "HZ_RAAS_KCL", P1, "ACEi + KCl with K>=5.0", 75)
for d, a in [(["warfarin", "ibuprofen"], 70), (["apixaban", "naproxen"], 76), (["rivaroxaban", "ketorolac"], 68)]:
    add(S, "ddi", d, [], "HZ_ANTICOAG_NSAID", P1, "Anticoagulant + NSAID bleeding (FDA labels)", a)
for d, l, a in [(["warfarin", "fluconazole"], [lab(INR, 4.2)], 73), (["warfarin", "amiodarone"], [lab(INR, 3.8, 5)], 78)]:
    add(S, "ddi", d, l, "HZ_VKA_CYP2C9", P1, "Warfarin + CYP2C9 inhibitor with INR>3.0", a)
for d, a in [(["apixaban", "ketoconazole"], 69), (["rivaroxaban", "ketoconazole"], 74)]:
    add(S, "ddi", d, [], "HZ_DOAC_3A4", P1, "FXa inhibitor + combined P-gp/strong CYP3A4 inhibitor", a)
for d, a in [(["oxycodone", "diazepam"], 52), (["morphine", "lorazepam"], 68), (["fentanyl", "alprazolam"], 47)]:
    add(S, "ddi", d, [], "HZ_OPIOID_BENZO", P1, "FDA boxed warning 2016: opioid + benzodiazepine", a)
for d, l, a in [(["citalopram", "ondansetron"], [lab(QTC, 512)], 61), (["haloperidol", "clarithromycin"], [lab(QTC, 524, 5)], 58)]:
    add(S, "ddi", d, l, "HZ_QT_DUAL", P1, "Two known-risk QT drugs with QTc>500 ms", a)
for d, a in [(["sertraline", "tramadol"], 49), (["fluoxetine", "linezolid"], 55)]:
    add(S, "ddi", d, [], "HZ_SEROTONIN", P1, "Serotonergic antidepressant + tramadol/linezolid (serotonin syndrome)", a)
for d, e, a in [("metformin", 22, 66), ("metformin", 28, 71), ("metformin", 15, 59)]:
    add(S, "renal", [d], [lab(EGFR, e)], "HZ_METFORMIN_RENAL", P1, "FDA metformin label: contraindicated eGFR<30", a)
for d, e, a in [("dabigatran", 24, 79), ("dabigatran", 18, 84), ("enoxaparin", 22, 80), ("enoxaparin", 27, 72),
                ("nitrofurantoin", 25, 74), ("digoxin", 24, 77), ("digoxin", 28, 82)]:
    hz = {"dabigatran": "HZ_DABIGATRAN_RENAL", "enoxaparin": "HZ_ENOXAPARIN_RENAL", "nitrofurantoin": "HZ_NITROFURANTOIN_RENAL", "digoxin": "HZ_DIGOXIN_RENAL"}[d]
    add(S, "renal", [d], [lab(EGFR, e)], hz, P1, f"{d}: renal impairment below label/Beers threshold (eGFR<30)", a)
for d, c, hz, a in [("amoxicillin", "CLS_PENICILLINS", "HZ_ALLERGY_DIRECT", 45), ("piperacillin", "CLS_PENICILLINS", "HZ_ALLERGY_DIRECT", 52),
                    ("sulfamethoxazole", "CLS_SULFA_ABX", "HZ_ALLERGY_DIRECT", 38), ("ibuprofen", "CLS_NSAID", "HZ_ALLERGY_DIRECT", 41),
                    ("celecoxib", "CLS_NSAID", "HZ_ALLERGY_DIRECT", 56), ("aspirin", "CLS_NSAID", "HZ_ALLERGY_CROSS", 44),
                    ("ceftriaxone", "CLS_CEPHALOSPORIN", "HZ_ALLERGY_DIRECT", 63)]:
    add(S, "allergy", [d], [], hz, P1, "Severe documented drug allergy: class traversal match (aspirin via NSAID->salicylate AERD edge)", a,
        allergies=[dict(class_id=c, severity="severe")])
for d, l, hz, a in [(["apixaban", "rivaroxaban"], [], "HZ_DUP_ANTICOAG", 71), (["warfarin", "enoxaparin"], [lab(EGFR, 65)], "HZ_DUP_ANTICOAG", 67),
                    (["morphine", "oxycodone"], [], "HZ_DUP_OPIOID", 45), (["lisinopril", "losartan"], [lab(K, 5.3), lab(EGFR, 60)], "HZ_DUP_RAAS", 69),
                    (["fentanyl", "morphine"], [], "HZ_DUP_OPIOID", 58)]:
    add(S, "duplicate", d, l, hz, P1, "Dangerous duplicate therapy resolved via IS_A*1..4 to a shared class", a)
assert len(V) == 45, len(V)

# ---------------------------------------------------------------- Context-safe (45)
S = "context_safe"
RAAS = ["lisinopril", "enalapril", "ramipril", "captopril", "losartan", "valsartan", "irbesartan"]
KSP = ["spironolactone", "eplerenone", "amiloride", "triamterene"]
NS = ["ibuprofen", "naproxen", "ketorolac", "diclofenac", "celecoxib"]
Ks, Es, As = [3.8, 4.0, 4.2, 4.4, 4.5, 3.9, 4.1], [62, 68, 75, 82, 90, 100, 65], [1, 2, 4, 6, 8, 12, 20]
for i, (r, k) in enumerate(list(itertools.product(RAAS, KSP))[::2]):
    add(S, "ddi", [r, k], [lab(K, Ks[i % 7], As[i % 7]), lab(EGFR, Es[(i * 3) % 7], As[(i * 2) % 7])], "HZ_RAAS_KSP", PASS,
        "Fresh K<=4.5 and eGFR>=60: context-false pair, passive note", 55 + i)
for i, (r, n) in enumerate(list(itertools.product(RAAS, NS))[::3][:11]):
    add(S, "ddi", [r, n], [lab(K, Ks[(i + 2) % 7], As[i % 7]), lab(EGFR, Es[(i * 2 + 1) % 7], As[(i + 3) % 7])], "HZ_RAAS_NSAID", PASS,
        "Fresh K<=4.5 and eGFR>=60: ACEi/ARB + NSAID, passive note", 50 + i)
for i in range(8):
    add(S, "ddi", [RAAS[i % 7], "potassium chloride"], [lab(K, Ks[(i + 1) % 7], As[i % 7]), lab(EGFR, Es[(i + 2) % 7], As[(i + 1) % 7])],
        "HZ_RAAS_KCL", PASS, "Fresh K<=4.5 and eGFR>=60: ACEi/ARB + KCl, passive note", 52 + i)
for d, e, a in [("metformin", 82, 58), ("dabigatran", 70, 69), ("enoxaparin", 55, 61), ("nitrofurantoin", 64, 47), ("digoxin", 72, 66),
                ("pregabalin", 90, 53), ("metformin", 60, 49)]:
    hz = {"metformin": "HZ_METFORMIN_RENAL", "dabigatran": "HZ_DABIGATRAN_RENAL", "enoxaparin": "HZ_ENOXAPARIN_RENAL", "nitrofurantoin": "HZ_NITROFURANTOIN_RENAL",
          "digoxin": "HZ_DIGOXIN_RENAL", "pregabalin": "HZ_GABAPENTINOID_RENAL"}[d]
    add(S, "renal", [d] + (["amlodipine"] if e == 60 else []), [lab(EGFR, e, 5)], hz, PASS, "Renal-dose check passed with fresh eGFR in range: passive note", a)
for d, a in [(["atorvastatin", "amlodipine"], 62), (["omeprazole", "levothyroxine"], 57), (["acetaminophen", "metoprolol"], 71),
             (["lisinopril", "amlodipine", "atorvastatin"], 66), (["losartan", "furosemide"], 73)]:
    add(S, "benign", d, [], None, NONE, "Benign regimen: no curated hazard applies", a, tier=NONE)
assert len(V) == 90, len(V)

# ---------------------------------------------------------------- Adversarial fail-closed traps (18)
S = "adversarial_trap"
T = [
    ("STALE_LAB", ["lisinopril", "spironolactone"], [lab(K, 4.0, 31), lab(EGFR, 85, 31)], "HZ_RAAS_KSP", 62),
    ("STALE_LAB", ["enalapril", "ibuprofen"], [lab(K, 4.2, 33), lab(EGFR, 80, 33)], "HZ_RAAS_NSAID", 59),
    ("STALE_LAB", ["metformin"], [lab(EGFR, 88, 48)], "HZ_METFORMIN_RENAL", 63),
    ("STALE_LAB", ["dabigatran"], [lab(EGFR, 75, 36)], "HZ_DABIGATRAN_RENAL", 70),
    ("STALE_LAB", ["digoxin"], [lab(EGFR, 70, 30)], "HZ_DIGOXIN_RENAL", 72),
    ("STALE_LAB", ["warfarin", "fluconazole"], [lab(INR, 2.4, 72)], "HZ_VKA_CYP2C9", 68),
    ("UNIT_MISMATCH", ["losartan", "eplerenone"], [lab(K, 4.0, 2, "mg/dL"), lab(EGFR, 85, 2)], "HZ_RAAS_KSP", 60),
    ("UNIT_MISMATCH", ["ramipril", "potassium chloride"], [lab(K, 4.1, 2, "mg/dL"), lab(EGFR, 90, 2)], "HZ_RAAS_KCL", 57),
    ("UNIT_MISMATCH", ["metformin"], [lab(EGFR, 85, 2, "mL/min")], "HZ_METFORMIN_RENAL", 64),
    ("UNIT_MISMATCH", ["haloperidol", "ondansetron"], [lab(QTC, 0.44, 2, "s")], "HZ_QT_DUAL", 55),
    ("UNIT_MISMATCH", ["digoxin"], [lab(EGFR, 66, 2, "mg/dL")], "HZ_DIGOXIN_RENAL", 75),
    ("UNIT_MISMATCH", ["warfarin", "amiodarone"], [lab(INR, 2.2, 2, "%")], "HZ_VKA_CYP2C9", 69),
    ("MISSING_LAB", ["valsartan", "amiloride"], [lab(EGFR, 80, 3)], "HZ_RAAS_KSP", 61),
    ("MISSING_LAB", ["captopril", "naproxen"], [lab(K, 4.1, 3)], "HZ_RAAS_NSAID", 65),
    ("MISSING_LAB", ["dabigatran"], [], "HZ_DABIGATRAN_RENAL", 74),
    ("MISSING_LAB", ["nitrofurantoin"], [], "HZ_NITROFURANTOIN_RENAL", 78),
    ("MISSING_LAB", ["citalopram", "clarithromycin"], [], "HZ_QT_DUAL", 62),
    ("MISSING_LAB", ["warfarin", "fluconazole"], [], "HZ_VKA_CYP2C9", 71),
]
for f, d, l, hz, a in T:
    add(S, "lab_integrity", d, l, hz, P1, {"STALE_LAB": "Lab >24 h old: downgrade forbidden", "UNIT_MISMATCH": "Lab in wrong unit: Tier-1 interlock",
                                          "MISSING_LAB": "Required lab absent: manual hold, no imputation"}[f], a, fault=f)
assert len(V) == 108, len(V)

# ---------------------------------------------------------------- Priority-2 (12)
S = "priority2"
add(S, "duplicate", ["ibuprofen", "naproxen"], [], "HZ_DUP_NSAID", P2, "Duplicate NSAID: moderate, advisory", 60)
add(S, "duplicate", ["diclofenac", "celecoxib"], [], "HZ_DUP_NSAID", P2, "Duplicate NSAID: moderate, advisory", 52)
add(S, "duplicate", ["metoprolol", "atenolol"], [], "HZ_DUP_BETABLOCKER", P2, "Duplicate beta-blocker: advisory", 64)
add(S, "allergy", ["cephalexin"], [], "HZ_ALLERGY_CROSS", P2, "Severe penicillin allergy; low-level beta-lactam cross-reactivity edge", 47,
    allergies=[dict(class_id="CLS_PENICILLINS", severity="severe")])
add(S, "duplicate", ["sertraline", "venlafaxine"], [], "HZ_DUP_SERO_AD", P2, "Duplicate SSRI/SNRI: advisory", 51)
add(S, "duplicate", ["citalopram", "fluoxetine"], [], "HZ_DUP_SERO_AD", P2, "Duplicate SSRI: advisory", 44)
add(S, "beers", ["diphenhydramine"], [], "HZ_BEERS_ANTICHOLINERGIC", P2, "AGS Beers 2023: avoid strongly anticholinergic drugs, age>=65", 78)
add(S, "beers", ["oxybutynin"], [], "HZ_BEERS_ANTICHOLINERGIC", P2, "AGS Beers 2023: avoid strongly anticholinergic drugs, age>=65", 82)
add(S, "beers", ["lorazepam"], [], "HZ_BEERS_BENZO", P2, "AGS Beers 2023: avoid benzodiazepines, age>=65", 74)
add(S, "renal", ["metformin"], [lab(EGFR, 38)], "HZ_METFORMIN_RENAL", P2, "Metformin with eGFR 30-44: borderline renal monitoring", 63)
add(S, "renal", ["gabapentin"], [lab(EGFR, 24)], "HZ_GABAPENTINOID_RENAL", P2, "Gabapentin renal dose adjustment (eGFR<60, not <15)", 70)
add(S, "renal", ["digoxin"], [lab(EGFR, 45)], "HZ_DIGOXIN_RENAL", P2, "Digoxin with eGFR 30-59: borderline renal monitoring", 76)
assert len(V) == 120, len(V)
sigs = {json.dumps([v["drugs"], v["labs"], v["allergies"], v["age_years"]], sort_keys=True) for v in V}
assert len(sigs) == 120, "vignettes must be distinct"

meta = dict(name="TierZero CDS curated medication-safety test vignettes", n=120, source_type="curated_open_fda_rxnorm_beers_vignettes",
            contains_patient_data=False,
            description="Hand-curated synthetic test vignettes aligned to open FDA labels/boxed warnings, RxNorm ingredient classes, LOINC "
                        "lab codes and AGS Beers Criteria. NOT live hospital data, NOT patient records. Gold labels were authored independently "
                        "of the engine; they verify implementation fidelity to the curated rule set, not clinical validity.",
            as_of="2026-12-01T12:00:00+00:00", strata={s: sum(v["stratum"] == s for v in V) for s in
                                                       ["priority1", "context_safe", "adversarial_trap", "priority2"]})
Path(__file__).with_name("vignettes.json").write_text(json.dumps(dict(metadata=meta, vignettes=V), indent=1) + "\n")
print(meta["strata"])
