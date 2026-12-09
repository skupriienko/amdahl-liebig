"""Property-based tests using Hypothesis."""

from __future__ import annotations

from hypothesis import given
from hypothesis import strategies as st

from amdahl_liebig import fit_usl_python, predict_usl, score_debye_heat, solve_liebig_minimum


@given(
    alpha=st.floats(min_value=0.0, max_value=0.4),
    beta=st.floats(min_value=0.0, max_value=0.02),
)
def test_usl_fit_non_negative_and_accurate(alpha: float, beta: float) -> None:
    pts = [(float(n), predict_usl(float(n), alpha, beta)) for n in (1, 2, 4, 8, 16)]
    fit = fit_usl_python(pts)
    assert fit.alpha >= 0.0
    assert fit.beta >= 0.0
    assert fit.amdahl_alpha >= 0.0
    assert fit.rmse < 1e-6


@given(
    cpu_cap=st.floats(min_value=1.0, max_value=500.0),
    io_cap=st.floats(min_value=1.0, max_value=500.0),
)
def test_liebig_utilization_bounded(cpu_cap: float, io_cap: float) -> None:
    res = solve_liebig_minimum({"cpu": (cpu_cap, 2.0), "io": (io_cap, 5.0)})
    assert res.max_units >= 0.0
    assert 0.0 <= res.bottleneck_severity <= 1.0
    for util in res.utilization_by_resource.values():
        assert 0.0 <= util <= 1.0 + 1e-9


@given(
    touches=st.lists(st.integers(min_value=0, max_value=200), min_size=1, max_size=15),
)
def test_debye_heat_bounded(touches: list[int]) -> None:
    events = [(f"file_{i}.py", t, float(t * 10 + 1)) for i, t in enumerate(touches)]
    res = score_debye_heat(events)
    assert 0.0 <= res.system_heat_index <= 1.0
    for score in res.hotspots:
        assert 0.0 <= score.heat_capacity <= 1.0
