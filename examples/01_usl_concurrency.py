"""Example 01: Fit Gunther USL and Amdahl's Law from concurrency benchmarks."""

from __future__ import annotations

import json

from amdahl_liebig import fit_usl, get_worker_backend, predict_usl


def main() -> None:
    observations = [
        (1.0, 120.0),
        (2.0, 224.0),
        (4.0, 396.0),
        (8.0, 588.0),
        (16.0, 642.0),
        (32.0, 510.0),
    ]
    fit = fit_usl(observations)
    print(f"Active backend: {get_worker_backend()} (used: {fit.backend})")
    print(json.dumps(fit.to_dict(), indent=2))
    if fit.n_max is not None:
        peak = predict_usl(fit.n_max, fit.alpha, fit.beta)
        print(f"Retrograde ceiling N_max={fit.n_max:.2f}, peak relative capacity={peak:.2f}x")


if __name__ == "__main__":
    main()
