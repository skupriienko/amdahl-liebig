"""amdahl-liebig: Deterministic concurrency scalability and bottleneck profiler."""

from amdahl_liebig.analyzer import analyze_scalability
from amdahl_liebig.liebig import detect_plateau, solve_liebig_minimum
from amdahl_liebig.models import (
    CriticalPeriodResult,
    DebyeFileScore,
    DebyeHeatResult,
    LiebigResult,
    PlateauResult,
    ResourceConstraint,
    ScalabilityReport,
    UniformitarianResult,
)
from amdahl_liebig.rust_core import UslFit, fit_usl, fit_usl_python, get_worker_backend, predict_usl
from amdahl_liebig.thermal import (
    audit_critical_period,
    detect_uniformitarian_creep,
    score_debye_heat,
)

__version__ = "1.0.0"

__all__ = [
    "CriticalPeriodResult",
    "DebyeFileScore",
    "DebyeHeatResult",
    "LiebigResult",
    "PlateauResult",
    "ResourceConstraint",
    "ScalabilityReport",
    "UniformitarianResult",
    "UslFit",
    "__version__",
    "analyze_scalability",
    "audit_critical_period",
    "detect_plateau",
    "detect_uniformitarian_creep",
    "fit_usl",
    "fit_usl_python",
    "get_worker_backend",
    "predict_usl",
    "score_debye_heat",
    "solve_liebig_minimum",
]
