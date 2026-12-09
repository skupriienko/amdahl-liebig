"""Example 02: Solve Liebig's barrel and detect S-curve diminishing returns."""

from __future__ import annotations

import json

from amdahl_liebig import detect_plateau, solve_liebig_minimum


def main() -> None:
    barrel = solve_liebig_minimum(
        {
            "cpu_cores": (64.0, 2.0),
            "disk_iops": (1200.0, 40.0),
            "token_quota": (250000.0, 10000.0),
            "review_bandwidth": (14.0, 1.0),
        }
    )
    print("Liebig Minimum:")
    print(json.dumps(barrel.to_dict(), indent=2))

    plateau = detect_plateau(
        [(1.0, 15.0), (2.0, 48.0), (3.0, 82.0), (4.0, 94.0), (5.0, 95.0), (6.0, 95.3)]
    )
    print("\nS-Curve Plateau:")
    print(json.dumps(plateau.to_dict(), indent=2))


if __name__ == "__main__":
    main()
