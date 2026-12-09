"""Example 03: Unified 6-law scalability, Debye thermal, creep, and lock-in audit."""

from __future__ import annotations

import json

from amdahl_liebig import analyze_scalability


def main() -> None:
    report = analyze_scalability(
        usl_points=[(1, 100), (2, 185), (4, 320), (8, 480), (16, 510), (32, 420)],
        resources={
            "cpu": (64.0, 2.0),
            "io": (1000.0, 50.0),
            "token_quota": (200000.0, 8000.0),
            "review_bandwidth": (12.0, 1.0),
        },
        plateau_series=[(1, 10), (2, 42), (3, 78), (4, 92), (5, 93), (6, 93.2)],
        file_events=[("src/core.py", 35, 980.0), ("src/db.py", 22, 450.0), ("src/cli.py", 4, 40.0)],
        creep_snapshots=[
            ("v1", 10.0, 4.0),
            ("v2", 10.9, 4.4),
            ("v3", 11.8, 4.9),
            ("v4", 13.0, 5.5),
        ],
        critical_milestones=[(0, 14, 20), (10, 16, 20), (40, 18, 20)],
    )
    print(json.dumps(report.to_dict(), indent=2))


if __name__ == "__main__":
    main()
