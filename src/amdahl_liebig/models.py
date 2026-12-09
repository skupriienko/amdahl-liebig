"""Typed data models for amdahl-liebig scalability and bottleneck analysis."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from amdahl_liebig.rust_core.fallback import UslFit


@dataclass(frozen=True, slots=True)
class ResourceConstraint:
    """Single resource stave in Liebig's barrel."""

    name: str
    capacity: float
    demand_per_unit: float
    unit: str = "units"


@dataclass(frozen=True, slots=True)
class LiebigResult:
    """Result of solving Liebig's Law of the Minimum across resources."""

    limiting_resource: str
    max_units: float
    headroom_by_resource: dict[str, float]
    utilization_by_resource: dict[str, float]
    bottleneck_severity: float

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a JSON-compatible dictionary."""
        return {
            "limiting_resource": self.limiting_resource,
            "max_units": round(self.max_units, 6),
            "headroom_by_resource": {
                k: round(v, 6) for k, v in self.headroom_by_resource.items()
            },
            "utilization_by_resource": {
                k: round(v, 6) for k, v in self.utilization_by_resource.items()
            },
            "bottleneck_severity": round(self.bottleneck_severity, 6),
        }


@dataclass(frozen=True, slots=True)
class PlateauResult:
    """S-curve diminishing-returns plateau detection result."""

    is_plateaued: bool
    marginal_gain: float
    peak_marginal_gain: float
    saturation_ratio: float
    recommended_stop_x: float | None
    slope_history: tuple[float, ...]

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a JSON-compatible dictionary."""
        return {
            "is_plateaued": self.is_plateaued,
            "marginal_gain": round(self.marginal_gain, 6),
            "peak_marginal_gain": round(self.peak_marginal_gain, 6),
            "saturation_ratio": round(self.saturation_ratio, 6),
            "recommended_stop_x": (
                round(self.recommended_stop_x, 6) if self.recommended_stop_x is not None else None
            ),
            "slope_history": [round(s, 6) for s in self.slope_history],
        }


@dataclass(frozen=True, slots=True)
class DebyeFileScore:
    """Debye thermal contention score for a single file or module."""

    path: str
    touches: int
    churn: float
    heat_capacity: float
    saturated: bool

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a JSON-compatible dictionary."""
        return {
            "path": self.path,
            "touches": self.touches,
            "churn": round(self.churn, 3),
            "heat_capacity": round(self.heat_capacity, 6),
            "saturated": self.saturated,
        }


@dataclass(frozen=True, slots=True)
class DebyeHeatResult:
    """Aggregated Debye thermal specific-heat file-contention result."""

    system_heat_index: float
    saturated_count: int
    hotspots: tuple[DebyeFileScore, ...]

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a JSON-compatible dictionary."""
        return {
            "system_heat_index": round(self.system_heat_index, 6),
            "saturated_count": self.saturated_count,
            "hotspots": [h.to_dict() for h in self.hotspots],
        }


@dataclass(frozen=True, slots=True)
class UniformitarianResult:
    """Uniformitarian gradual architectural creep detection result."""

    creep_rate: float
    cumulative_drift: float
    is_gradual_erosion: bool
    flagged_steps: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a JSON-compatible dictionary."""
        return {
            "creep_rate": round(self.creep_rate, 6),
            "cumulative_drift": round(self.cumulative_drift, 6),
            "is_gradual_erosion": self.is_gradual_erosion,
            "flagged_steps": list(self.flagged_steps),
        }


@dataclass(frozen=True, slots=True)
class CriticalPeriodResult:
    """Critical-period early architectural lock-in audit result."""

    lock_in_risk: str
    early_rigidity_score: float
    plasticity_remaining: float
    early_lock_ratio: float

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a JSON-compatible dictionary."""
        return {
            "lock_in_risk": self.lock_in_risk,
            "early_rigidity_score": round(self.early_rigidity_score, 6),
            "plasticity_remaining": round(self.plasticity_remaining, 6),
            "early_lock_ratio": round(self.early_lock_ratio, 6),
        }


@dataclass(frozen=True, slots=True)
class ScalabilityReport:
    """Unified report composing all six scalability and bottleneck laws."""

    usl: UslFit | None
    liebig: LiebigResult | None
    plateau: PlateauResult | None
    debye_heat: DebyeHeatResult | None
    uniformitarian: UniformitarianResult | None
    critical_period: CriticalPeriodResult | None

    def to_dict(self) -> dict[str, Any]:
        """Serialize all populated sections into a JSON-compatible dictionary."""
        return {
            "usl": self.usl.to_dict() if self.usl is not None else None,
            "liebig": self.liebig.to_dict() if self.liebig is not None else None,
            "plateau": self.plateau.to_dict() if self.plateau is not None else None,
            "debye_heat": self.debye_heat.to_dict() if self.debye_heat is not None else None,
            "uniformitarian": (
                self.uniformitarian.to_dict() if self.uniformitarian is not None else None
            ),
            "critical_period": (
                self.critical_period.to_dict() if self.critical_period is not None else None
            ),
        }
