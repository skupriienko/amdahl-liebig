"""Liebig's Law of the Minimum (#43) and S-curve plateau detector (#66)."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence

from amdahl_liebig.models import LiebigResult, PlateauResult, ResourceConstraint


def solve_liebig_minimum(
    resources: Mapping[str, tuple[float, float]] | Sequence[ResourceConstraint],
) -> LiebigResult:
    """Solve Liebig's barrel across CPU, I/O, token-quota, and review-bandwidth staves."""
    constraints: list[ResourceConstraint] = []
    if isinstance(resources, Mapping):
        for name, (cap, demand) in resources.items():
            constraints.append(
                ResourceConstraint(name=name, capacity=float(cap), demand_per_unit=float(demand))
            )
    else:
        constraints = list(resources)

    if not constraints:
        raise ValueError("At least one resource constraint is required")

    max_by_name: dict[str, float] = {}
    for item in constraints:
        if not (math.isfinite(item.capacity) and math.isfinite(item.demand_per_unit)):
            raise ValueError(f"Resource '{item.name}' must have finite capacity and demand")
        if item.capacity < 0.0 or item.demand_per_unit <= 0.0:
            raise ValueError(
                f"Resource '{item.name}' must have capacity >= 0 and demand_per_unit > 0"
            )
        max_by_name[item.name] = item.capacity / item.demand_per_unit

    limiting_resource = min(max_by_name, key=lambda k: (max_by_name[k], k))
    max_units = max_by_name[limiting_resource]

    headroom_by_resource = {
        item.name: max(0.0, item.capacity - (max_units * item.demand_per_unit))
        for item in constraints
    }
    utilization_by_resource = {
        item.name: (
            min(1.0, (max_units * item.demand_per_unit) / item.capacity)
            if item.capacity > 0.0
            else 1.0
        )
        for item in constraints
    }

    sorted_caps = sorted(max_by_name.values())
    if len(sorted_caps) == 1:
        severity = 0.0
    else:
        next_cap = sorted_caps[1]
        severity = 1.0 - (max_units / next_cap) if next_cap > 0.0 else 0.0

    return LiebigResult(
        limiting_resource=limiting_resource,
        max_units=max_units,
        headroom_by_resource=headroom_by_resource,
        utilization_by_resource=utilization_by_resource,
        bottleneck_severity=max(0.0, min(1.0, severity)),
    )


def detect_plateau(
    series: Sequence[tuple[float, float]],
    *,
    threshold: float = 0.05,
    window: int = 2,
) -> PlateauResult:
    """Detect S-curve diminishing-returns plateau along (effort_x, outcome_y) points."""
    if len(series) < 3:
        raise ValueError("At least 3 (x, y) points are required for plateau detection")
    if threshold <= 0.0 or threshold >= 1.0:
        raise ValueError("threshold must be in (0, 1)")
    if window < 1:
        raise ValueError("window must be >= 1")

    pts = sorted((float(x), float(y)) for x, y in series)
    for x, y in pts:
        if not (math.isfinite(x) and math.isfinite(y)):
            raise ValueError("All series points must be finite")

    slopes: list[float] = []
    xs: list[float] = []
    for idx in range(1, len(pts)):
        dx = pts[idx][0] - pts[idx - 1][0]
        if dx <= 0.0:
            raise ValueError("Series x coordinates must be strictly increasing")
        dy = pts[idx][1] - pts[idx - 1][1]
        slopes.append(dy / dx)
        xs.append(pts[idx][0])

    peak_slope = max(slopes)
    if peak_slope <= 1e-12:
        return PlateauResult(
            is_plateaued=True,
            marginal_gain=0.0,
            peak_marginal_gain=0.0,
            saturation_ratio=1.0,
            recommended_stop_x=xs[0],
            slope_history=tuple(slopes),
        )

    tail = slopes[-min(window, len(slopes)) :]
    recent_slope = sum(tail) / float(len(tail))
    normalized_recent = max(0.0, recent_slope) / peak_slope
    is_plateaued = normalized_recent <= threshold
    saturation_ratio = max(0.0, min(1.0, 1.0 - normalized_recent))

    recommended_stop_x: float | None = None
    peak_idx = slopes.index(peak_slope)
    for idx in range(peak_idx + 1, len(slopes)):
        if max(0.0, slopes[idx]) / peak_slope <= threshold:
            recommended_stop_x = xs[idx]
            break

    return PlateauResult(
        is_plateaued=is_plateaued,
        marginal_gain=recent_slope,
        peak_marginal_gain=peak_slope,
        saturation_ratio=saturation_ratio,
        recommended_stop_x=recommended_stop_x,
        slope_history=tuple(slopes),
    )
