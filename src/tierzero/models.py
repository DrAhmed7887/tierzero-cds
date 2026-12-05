"""Plain dataclasses shared by store, engine, baseline and exporters."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Optional


@dataclass
class LabObservation:
    loinc_code: str
    value: float
    unit: str
    measured_at: str  # ISO-8601
    analyte: str = ""


@dataclass
class AllergyRecord:
    class_id: str            # DrugClass concept_id the patient reacts to
    severity: str = "severe"  # severe | mild
    reaction: str = "anaphylaxis"
    allergy_id: str = ""


@dataclass
class MedicationOrder:
    rxnorm_id: str
    order_id: str = ""


@dataclass
class PatientContext:
    patient_id: str
    visit_id: str
    age_years: int
    as_of: str
    orders: list = field(default_factory=list)      # list[MedicationOrder]
    labs: list = field(default_factory=list)        # list[LabObservation]
    allergies: list = field(default_factory=list)   # list[AllergyRecord]


@dataclass
class TraversalEdge:
    source: str
    rel: str
    target: str


@dataclass
class AlertAssessment:
    hazard_id: str
    title: str
    domain: str
    priority: str          # PRIORITY_1_HARD_STOP | PRIORITY_2_ADVISORY | DOWNGRADED_PASSIVE_NOTE
    control_tier: str
    fault: Optional[str]
    drugs: list
    iso_p1: float
    iso_p2: float
    iso_p: float
    iso_risk: float
    severity: int
    rpn: int
    rationale: str
    harm: str
    control: str
    evidence: str
    nodes: list = field(default_factory=list)
    edges: list = field(default_factory=list)   # list[TraversalEdge-as-dict]
    cypher: str = ""

    @property
    def interruptive(self) -> bool:
        return self.priority == "PRIORITY_1_HARD_STOP"


@dataclass
class OverrideDecision:
    seq: int
    kind: str            # DECISION | UNDO
    hold_id: str
    pharmacist_id: str
    action: str          # APPROVE_OVERRIDE | REJECT_ORDER | UNDO
    rationale: str
    ts: str
    target_seq: int      # -1 unless UNDO
    prev_hash: str
    hash: str


@dataclass
class EvaluationResult:
    visit_id: str
    final_priority: str   # PRIORITY_1_HARD_STOP | PRIORITY_2_ADVISORY | DOWNGRADED_PASSIVE_NOTE | NO_ALERT
    assessments: list = field(default_factory=list)
    hold_id: Optional[str] = None
    latency_ms: float = 0.0

    @property
    def interruptive(self) -> bool:
        return self.final_priority == "PRIORITY_1_HARD_STOP"

    @property
    def faults(self) -> list:
        return [a.fault for a in self.assessments if a.fault]

    def hazard_ids(self) -> list:
        return [a.hazard_id for a in self.assessments]

    def to_dict(self) -> dict:
        return {
            "visit_id": self.visit_id, "final_priority": self.final_priority,
            "interruptive": self.interruptive, "hold_id": self.hold_id,
            "assessments": [asdict(a) for a in self.assessments],
        }
