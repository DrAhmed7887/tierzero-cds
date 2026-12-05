"""TierZero CDS: deterministic medication-safety prioritisation on an embedded Relate graph."""
from pathlib import Path

__version__ = "0.1.0"
ROOT = Path(__file__).resolve().parents[2]
STORE_DIR = ROOT / "store"
RL_PATH = STORE_DIR / "tierzero.rl"
VAULT_DIR = STORE_DIR / "vault"
EVAL_DIR = ROOT / "eval"
WEB_DIR = ROOT / "web"
AS_OF = "2026-12-01T12:00:00+00:00"  # fixed reference clock for reproducible runs
