"""Deterministic 1:1 Python fallback for Gunther USL and Amdahl's Law fitting."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class UslFit:
    """Fitted Gunther Universal Scalability Law and Amdahl's Law parameters."""

    alpha: float
    beta: float
    n_max: float | None
    c_max: float | None
    amdahl_alpha: float
    r_squared: float
    rmse: float
    backend: str = "python"

    def to_dict(self) -> dict[str, float | str | None]:
        """Serialize the fit result into a JSON-compatible dictionary."""
        return {
            "alpha": round(self.alpha, 12),
            "beta": round(self.beta, 12),
            "n_max": round(self.n_max, 6) if self.n_max is not None else None,
            "c_max": round(self.c_max, 6) if self.c_max is not None else None,
            "amdahl_alpha": round(self.amdahl_alpha, 12),
            "r_squared": round(self.r_squared, 9),
            "rmse": round(self.rmse, 9),
            "backend": self.backend,
        }


def predict_usl(n: float, alpha: float, beta: float) -> float:
    """Evaluate Gunther USL capacity C(N) = N / (1 + alpha*(N-1) + beta*N*(N-1))."""
    if n <= 0.0:
        return 0.0
    denom = 1.0 + alpha * (n - 1.0) + beta * n * (n - 1.0)
    if denom <= 0.0:
        return 0.0
    return n / denom


def _compute_sse(points: list[tuple[float, float]], alpha: float, beta: float) -> float:
    sse = 0.0
    for n, c in points:
        diff = c - predict_usl(n, alpha, beta)
        sse += diff * diff
    return sse


def fit_usl_python(
    raw_points: Sequence[tuple[float, float]],
    *,
    normalize: bool = True,
) -> UslFit:
    """Fit Gunther USL and Amdahl's Law from (N, C) pairs using deterministic NNLS."""
    if len(raw_points) < 2:
        raise ValueError("At least 2 (N, C) observations are required")
    for n, c in raw_points:
        if not (math.isfinite(n) and math.isfinite(c)) or n < 1.0 or c <= 0.0:
            raise ValueError("All observations must have finite N >= 1 and C > 0")

    base_c = 1.0
    if normalize:
        for n, c in raw_points:
            if abs(n - 1.0) <= 1e-9:
                base_c = c
                break

    points = [(float(n), float(c) / base_c) for n, c in raw_points]

    s11 = 0.0
    s12 = 0.0
    s22 = 0.0
    sy1 = 0.0
    sy2 = 0.0
    for n, c in points:
        x1 = n - 1.0
        x2 = n * (n - 1.0)
        y = (n / c) - 1.0
        s11 += x1 * x1
        s12 += x1 * x2
        s22 += x2 * x2
        sy1 += x1 * y
        sy2 += x2 * y

    amdahl_alpha = max(0.0, sy1 / s11) if s11 > 1e-12 else 0.0
    det = s11 * s22 - s12 * s12
    if abs(det) > 1e-12:
        alpha = (s22 * sy1 - s12 * sy2) / det
        beta = (s11 * sy2 - s12 * sy1) / det
    else:
        alpha = amdahl_alpha
        beta = 0.0

    if alpha < 0.0 or beta < 0.0:
        a_only = max(0.0, sy1 / s11) if s11 > 1e-12 else 0.0
        b_only = max(0.0, sy2 / s22) if s22 > 1e-12 else 0.0
        if alpha < 0.0 and beta < 0.0:
            if _compute_sse(points, a_only, 0.0) <= _compute_sse(points, 0.0, b_only):
                alpha, beta = a_only, 0.0
            else:
                alpha, beta = 0.0, b_only
        elif alpha < 0.0:
            alpha, beta = 0.0, b_only
        else:
            alpha, beta = a_only, 0.0

    n_max: float | None = None
    c_max: float | None = None
    if beta > 1e-12:
        if alpha >= 1.0:
            n_max = 1.0
            c_max = predict_usl(1.0, alpha, beta)
        else:
            n_max = math.sqrt((1.0 - alpha) / beta)
            c_max = predict_usl(n_max, alpha, beta)

    n_pts = float(len(points))
    mean_c = sum(c for _, c in points) / n_pts
    sse = 0.0
    sst = 0.0
    for n, c in points:
        err = c - predict_usl(n, alpha, beta)
        sse += err * err
        dev = c - mean_c
        sst += dev * dev

    rmse = math.sqrt(sse / n_pts)
    if sst > 1e-12:
        r_squared = 1.0 - (sse / sst)
    elif sse <= 1e-12:
        r_squared = 1.0
    else:
        r_squared = 0.0

    return UslFit(
        alpha=alpha,
        beta=beta,
        n_max=n_max,
        c_max=c_max,
        amdahl_alpha=amdahl_alpha,
        r_squared=r_squared,
        rmse=rmse,
        backend="python",
    )
