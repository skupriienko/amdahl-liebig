"""Unified scalability analyzer composing all six core models."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from amdahl_liebig.liebig import detect_plateau, solve_liebig_minimum
from amdahl_liebig.models import ResourceConstraint, ScalabilityReport
from amdahl_liebig.rust_core.worker import fit_usl
from amdahl_liebig.thermal import (
    audit_critical_period,
    detect_uniformitarian_creep,
    score_debye_heat,
)


def analyze_scalability(
    *,
    usl_points: Sequence[tuple[float, float]] | None = None,
    resources: Mapping[str, tuple[float, float]] | Sequence[ResourceConstraint] | None = None,
    plateau_series: Sequence[tuple[float, float]] | None = None,
    file_events: Sequence[tuple[str, int, float]] | Mapping[str, tuple[int, float]] | None = None,
    creep_snapshots: Sequence[tuple[str, float, float]] | None = None,
    critical_milestones: Sequence[tuple[int, int, int]] | None = None,
    normalize_usl: bool = True,
    prefer_rust: bool = True,
) -> ScalabilityReport:
    """Run any combination of the six scalability and bottleneck analyzers."""
    usl_res = (
        fit_usl(usl_points, normalize=normalize_usl, prefer_rust=prefer_rust)
        if usl_points is not None
        else None
    )
    liebig_res = solve_liebig_minimum(resources) if resources is not None else None
    plateau_res = detect_plateau(plateau_series) if plateau_series is not None else None
    debye_res = score_debye_heat(file_events) if file_events is not None else None
    creep_res = (
        detect_uniformitarian_creep(creep_snapshots) if creep_snapshots is not None else None
    )
    cp_res = audit_critical_period(critical_milestones) if critical_milestones is not None else None

    return ScalabilityReport(
        usl=usl_res,
        liebig=liebig_res,
        plateau=plateau_res,
        debye_heat=debye_res,
        uniformitarian=creep_res,
        critical_period=cp_res,
    )
