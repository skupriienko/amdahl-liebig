"""Mutation-testing sentinel tests targeting boundary conditions."""

from __future__ import annotations

import pytest

from amdahl_liebig import (
    audit_critical_period,
    detect_plateau,
    detect_uniformitarian_creep,
    fit_usl_python,
    solve_liebig_minimum,
)


def test_mutation_sentinels_boundary_conditions() -> None:
    # Exact boundary: beta == 0 -> n_max must be None (not 0 or inf)
    fit = fit_usl_python([(1.0, 1.0), (2.0, 2.0), (4.0, 4.0)])
    assert fit.n_max is None
    assert fit.c_max is None

    # Exact tie-breaking and single-resource severity == 0.0
    single = solve_liebig_minimum({"cpu": (10.0, 2.0)})
    assert single.bottleneck_severity == pytest.approx(0.0)
    assert single.max_units == pytest.approx(5.0)

    # Plateau boundary: strictly linear increasing gains are NOT plateaued
    linear = detect_plateau([(1.0, 10.0), (2.0, 20.0), (3.0, 30.0), (4.0, 40.0)], threshold=0.05)
    assert linear.is_plateaued is False
    assert linear.recommended_stop_x is None

    # Uniformitarian boundary: sudden single spike is NOT gradual erosion
    spike = detect_uniformitarian_creep([("a", 10.0, 0.0), ("b", 20.0, 0.0)], spike_limit=0.15)
    assert spike.is_gradual_erosion is False

    # Critical period boundary: low early lock-in -> low risk
    plastic = audit_critical_period([(0, 1, 20), (10, 2, 20), (40, 4, 20)])
    assert plastic.lock_in_risk == "low"
