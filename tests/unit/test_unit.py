"""Unit tests for amdahl-liebig models and core algorithms."""

from __future__ import annotations

import pytest

from amdahl_liebig import (
    ResourceConstraint,
    audit_critical_period,
    detect_plateau,
    detect_uniformitarian_creep,
    fit_usl_python,
    predict_usl,
    score_debye_heat,
    solve_liebig_minimum,
)


def test_usl_python_recovers_alpha_beta_and_nmax() -> None:
    alpha, beta = 0.05, 0.004
    pts = [(float(n), predict_usl(float(n), alpha, beta)) for n in (1, 2, 4, 8, 16, 32)]
    fit = fit_usl_python(pts)
    assert abs(fit.alpha - alpha) < 1e-9
    assert abs(fit.beta - beta) < 1e-9
    assert fit.n_max is not None
    assert abs(fit.n_max - ((1.0 - alpha) / beta) ** 0.5) < 1e-6
    assert fit.r_squared > 0.999999


def test_usl_rejects_invalid_inputs() -> None:
    with pytest.raises(ValueError, match="At least 2"):
        fit_usl_python([(1.0, 1.0)])
    with pytest.raises(ValueError, match="N >= 1"):
        fit_usl_python([(0.5, 1.0), (2.0, 1.8)])


def test_liebig_minimum_identifies_limiting_stave() -> None:
    res = solve_liebig_minimum(
        [
            ResourceConstraint("cpu", 64.0, 2.0),
            ResourceConstraint("io", 1000.0, 50.0),
            ResourceConstraint("token_quota", 200000.0, 8000.0),
            ResourceConstraint("review_bandwidth", 12.0, 1.0),
        ]
    )
    assert res.limiting_resource == "review_bandwidth"
    assert res.max_units == pytest.approx(12.0)
    assert res.headroom_by_resource["review_bandwidth"] == pytest.approx(0.0)
    assert res.utilization_by_resource["review_bandwidth"] == pytest.approx(1.0)


def test_plateau_detector_flags_diminishing_returns() -> None:
    series = [
        (1.0, 10.0),
        (2.0, 35.0),
        (3.0, 75.0),
        (4.0, 95.0),
        (5.0, 96.0),
        (6.0, 96.2),
    ]
    res = detect_plateau(series, threshold=0.05, window=2)
    assert res.is_plateaued is True
    assert res.recommended_stop_x == pytest.approx(5.0)
    assert res.saturation_ratio > 0.9


def test_debye_heat_scores_saturated_files() -> None:
    res = score_debye_heat(
        [
            ("src/core.py", 40, 1200.0),
            ("src/api.py", 28, 600.0),
            ("src/util.py", 4, 30.0),
        ],
        debye_threshold=0.65,
    )
    assert res.saturated_count == 2
    assert res.hotspots[0].path == "src/core.py"
    assert res.hotspots[0].saturated is True
    assert res.hotspots[-1].saturated is False


def test_uniformitarian_creep_detects_gradual_erosion() -> None:
    snapshots = [
        ("v1", 10.0, 5.0),
        ("v2", 10.8, 5.4),
        ("v3", 11.7, 5.8),
        ("v4", 12.8, 6.4),
        ("v5", 14.0, 7.0),
    ]
    res = detect_uniformitarian_creep(snapshots, spike_limit=0.15, creep_threshold=0.20)
    assert res.is_gradual_erosion is True
    assert res.creep_rate == pytest.approx(1.0)
    assert res.cumulative_drift > 0.25


def test_critical_period_audits_early_lock_in() -> None:
    res = audit_critical_period([(0, 16, 20), (10, 18, 20), (40, 19, 20)])
    assert res.lock_in_risk == "high"
    assert res.plasticity_remaining == pytest.approx(0.05)


def test_cli_handles_negative_points_and_missing_value() -> None:
    from amdahl_liebig import cli

    assert cli.main(["usl", "--points", "-5:-2.5,1:10"]) == 2
    assert cli.main(["usl", "--points"]) == 2
