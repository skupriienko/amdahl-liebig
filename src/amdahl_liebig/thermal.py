"""Debye thermal file-contention (#126), Uniformitarian creep (#68), and Critical-Period (#94)."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence

from amdahl_liebig.models import (
    CriticalPeriodResult,
    DebyeFileScore,
    DebyeHeatResult,
    UniformitarianResult,
)


def score_debye_heat(
    file_events: Sequence[tuple[str, int, float]] | Mapping[str, tuple[int, float]],
    *,
    debye_threshold: float = 0.65,
) -> DebyeHeatResult:
    """Compute Debye specific-heat file-contention scores across modified files."""
    if debye_threshold <= 0.0 or debye_threshold > 1.0:
        raise ValueError("debye_threshold must be in (0, 1]")

    entries: list[tuple[str, int, float]] = []
    if isinstance(file_events, Mapping):
        for path, (touches, churn) in file_events.items():
            entries.append((path, int(touches), float(churn)))
    else:
        entries = [(str(p), int(t), float(c)) for p, t, c in file_events]

    if not entries:
        raise ValueError("At least one file event entry is required")

    for path, touches, churn in entries:
        if touches < 0 or churn < 0.0 or not math.isfinite(churn):
            raise ValueError(f"Invalid touches/churn for '{path}'")

    max_touches = max(t for _, t, _ in entries)
    denom = float(max_touches) if max_touches > 0 else 1.0

    scored: list[DebyeFileScore] = []
    weighted_sum = 0.0
    total_weight = 0.0
    saturated_count = 0

    for path, touches, churn in entries:
        x = float(touches) / denom
        if x < debye_threshold:
            cv = (x / debye_threshold) ** 3
            saturated = False
        else:
            cv = 1.0 - 0.1 * math.exp(-(x - debye_threshold) * 4.0)
            saturated = True
            saturated_count += 1
        cv = max(0.0, min(1.0, cv))
        weight = 1.0 + math.log1p(churn)
        weighted_sum += cv * weight
        total_weight += weight
        scored.append(
            DebyeFileScore(
                path=path,
                touches=touches,
                churn=churn,
                heat_capacity=cv,
                saturated=saturated,
            )
        )

    scored.sort(key=lambda item: (-item.heat_capacity, -item.touches, item.path))
    system_heat = weighted_sum / total_weight if total_weight > 0.0 else 0.0
    return DebyeHeatResult(
        system_heat_index=system_heat,
        saturated_count=saturated_count,
        hotspots=tuple(scored),
    )


def detect_uniformitarian_creep(
    snapshots: Sequence[tuple[str, float, float]],
    *,
    spike_limit: float = 0.15,
    creep_threshold: float = 0.20,
) -> UniformitarianResult:
    """Detect gradual uniformitarian architectural creep across chronological snapshots."""
    if len(snapshots) < 2:
        raise ValueError("At least 2 chronological snapshots are required")

    cleaned: list[tuple[str, float, float]] = []
    for label, complexity, coupling in snapshots:
        if not (math.isfinite(complexity) and math.isfinite(coupling)):
            raise ValueError(f"Snapshot '{label}' has non-finite metrics")
        cleaned.append((str(label), float(complexity), float(coupling)))

    scores = [c + k for _, c, k in cleaned]
    start_val = scores[0]
    end_val = scores[-1]
    base = max(abs(start_val), 1.0)
    cumulative_drift = (end_val - start_val) / base

    step_deltas: list[float] = []
    flagged: list[str] = []
    for idx in range(1, len(cleaned)):
        prev = max(abs(scores[idx - 1]), 1.0)
        rel_delta = (scores[idx] - scores[idx - 1]) / prev
        step_deltas.append(rel_delta)
        if 0.0 < rel_delta <= spike_limit:
            flagged.append(cleaned[idx][0])

    positive_steps = sum(1 for d in step_deltas if d > 0.0)
    creep_rate = float(positive_steps) / float(len(step_deltas))
    no_single_spike = all(d <= spike_limit for d in step_deltas)
    is_gradual = cumulative_drift >= creep_threshold and no_single_spike and creep_rate >= 0.5

    return UniformitarianResult(
        creep_rate=creep_rate,
        cumulative_drift=cumulative_drift,
        is_gradual_erosion=is_gradual,
        flagged_steps=tuple(flagged),
    )


def audit_critical_period(
    milestones: Sequence[tuple[int, int, int]],
    *,
    early_window_ratio: float = 0.25,
) -> CriticalPeriodResult:
    """Audit early architectural lock-in vs remaining plasticity (#94)."""
    if len(milestones) < 2:
        raise ValueError("At least 2 milestones (step, locked_apis, total_apis) are required")
    if early_window_ratio <= 0.0 or early_window_ratio >= 1.0:
        raise ValueError("early_window_ratio must be in (0, 1)")

    ordered = sorted((int(s), int(locked), int(total)) for s, locked, total in milestones)
    for step, locked, total in ordered:
        if step < 0 or locked < 0 or total <= 0 or locked > total:
            raise ValueError("Milestones must satisfy step >= 0, 0 <= locked <= total, total > 0")

    max_step = ordered[-1][0]
    min_step = ordered[0][0]
    span = max(1, max_step - min_step)
    cutoff = min_step + span * early_window_ratio

    early_ratios = [
        float(locked) / float(total) for step, locked, total in ordered if step <= cutoff
    ]
    if not early_ratios:
        early_ratios = [float(ordered[0][1]) / float(ordered[0][2])]

    early_lock_ratio = max(early_ratios)
    final_lock_ratio = float(ordered[-1][1]) / float(ordered[-1][2])
    early_rigidity_score = max(0.0, min(1.0, (early_lock_ratio + final_lock_ratio) / 2.0))
    plasticity_remaining = max(0.0, 1.0 - final_lock_ratio)

    if early_lock_ratio >= 0.75 and plasticity_remaining <= 0.25:
        risk = "high"
    elif early_lock_ratio >= 0.50 or plasticity_remaining <= 0.40:
        risk = "medium"
    else:
        risk = "low"

    return CriticalPeriodResult(
        lock_in_risk=risk,
        early_rigidity_score=early_rigidity_score,
        plasticity_remaining=plasticity_remaining,
        early_lock_ratio=early_lock_ratio,
    )
