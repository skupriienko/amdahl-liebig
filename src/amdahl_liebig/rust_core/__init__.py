"""Pure safe Rust worker bridge with deterministic 1:1 Python fallback."""

from amdahl_liebig.rust_core.fallback import UslFit, fit_usl_python, predict_usl
from amdahl_liebig.rust_core.worker import fit_usl, get_worker_backend

__all__ = [
    "UslFit",
    "fit_usl",
    "fit_usl_python",
    "get_worker_backend",
    "predict_usl",
]
