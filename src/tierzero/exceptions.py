"""Typed clinical-safety failures. Each one maps to a fail-closed control tier."""


class ClinicalSafetyError(Exception):
    """Base class: raising it means automated downgrade is forbidden."""
    fault = "CLINICAL_SAFETY"
    control_tier = "TIER_2_HARD_STOP_HOLD"


class UnitMismatchError(ClinicalSafetyError):
    fault = "UNIT_MISMATCH"
    control_tier = "TIER_1_BLOCK_INVALID_UNIT"


class StaleLabCacheError(ClinicalSafetyError):
    fault = "STALE_LAB"
    control_tier = "TIER_2_HARD_STOP_HOLD"


class MissingLabError(ClinicalSafetyError):
    fault = "MISSING_LAB"
    control_tier = "TIER_2_MANUAL_LAB_HOLD"


class OverrideGateError(ClinicalSafetyError):
    """Pharmacist override refused (blank id, short rationale, bad hold, bad undo)."""
    fault = "OVERRIDE_GATE"
    control_tier = "TIER_2_PROTECTIVE_HARD_STOP"
