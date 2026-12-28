"""Zero-dependency CLI for amdahl-liebig."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from amdahl_liebig.analyzer import analyze_scalability
from amdahl_liebig.liebig import solve_liebig_minimum
from amdahl_liebig.mcp_server import main as mcp_main
from amdahl_liebig.rust_core.worker import fit_usl
from amdahl_liebig.thermal import score_debye_heat


def _parse_points(raw: str) -> list[tuple[float, float]]:
    points: list[tuple[float, float]] = []
    for item in raw.split(","):
        cleaned = item.strip()
        if not cleaned:
            continue
        left, right = cleaned.split(":", maxsplit=1)
        points.append((float(left), float(right)))
    return points


def _parse_resources(raw: str) -> dict[str, tuple[float, float]]:
    resources: dict[str, tuple[float, float]] = {}
    for item in raw.split(","):
        cleaned = item.strip()
        if not cleaned:
            continue
        name, spec = cleaned.split("=", maxsplit=1)
        cap_s, dem_s = spec.split(":", maxsplit=1)
        resources[name.strip()] = (float(cap_s), float(dem_s))
    return resources


def _parse_events(raw: str) -> list[tuple[str, int, float]]:
    events: list[tuple[str, int, float]] = []
    for item in raw.split(","):
        cleaned = item.strip()
        if not cleaned:
            continue
        path, touches_s, churn_s = cleaned.split(":", maxsplit=2)
        events.append((path.strip(), int(touches_s), float(churn_s)))
    return events


def _load_json(path: str) -> dict[str, Any]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Input JSON must be an object")
    return data


_VALUE_FLAGS = frozenset({"--points", "--resources", "--events", "--input"})
_KNOWN_FLAGS = _VALUE_FLAGS | frozenset({"-h", "--help", "--no-normalize", "--python-only"})


def _normalize_argv(argv: Sequence[str]) -> list[str]:
    """Bind negative coordinate values (e.g. '--points' '-5:-2.5,1:10') as '--flag=value'."""
    normalized: list[str] = []
    items = list(argv)
    idx = 0
    while idx < len(items):
        token = items[idx]
        if (
            token in _VALUE_FLAGS
            and idx + 1 < len(items)
            and items[idx + 1].startswith("-")
            and items[idx + 1] not in _KNOWN_FLAGS
        ):
            normalized.append(f"{token}={items[idx + 1]}")
            idx += 2
            continue
        normalized.append(token)
        idx += 1
    return normalized


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="amdahl-liebig",
        description="Deterministic concurrency scalability and bottleneck profiler.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_usl = sub.add_parser("usl", help="Fit Gunther USL & Amdahl's Law from (N, C) points.")
    p_usl.add_argument("--points", help="Comma-separated N:C pairs, e.g. '1:100,2:185,4:320'")
    p_usl.add_argument("--input", help="Path to JSON file containing {'points': [[n, c], ...]}")
    p_usl.add_argument("--no-normalize", action="store_true", help="Do not normalize by C(1)")
    p_usl.add_argument("--python-only", action="store_true", help="Force Python fallback")

    p_liebig = sub.add_parser("liebig", help="Solve Liebig's Law of the Minimum across resources.")
    p_liebig.add_argument(
        "--resources",
        help="Comma-separated name=capacity:demand pairs, e.g. 'cpu=64:2,io=1000:50'",
    )
    p_liebig.add_argument("--input", help="Path to JSON file containing {'resources': {...}}")

    p_thermal = sub.add_parser("thermal", help="Compute Debye thermal file-contention scores.")
    p_thermal.add_argument(
        "--events",
        help="Comma-separated path:touches:churn triples, e.g. 'auth.py:18:420,db.py:12:310'",
    )
    p_thermal.add_argument("--input", help="Path to JSON file containing {'file_events': [...]}")

    p_audit = sub.add_parser("audit", help="Run full multi-law scalability audit from JSON.")
    p_audit.add_argument("--input", required=True, help="Path to JSON input payload")

    sub.add_parser("mcp", help="Run Stdio JSON-RPC 2.0 MCP server.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point for the amdahl-liebig CLI."""
    parser = _build_parser()
    raw_argv = list(argv) if argv is not None else sys.argv[1:]
    try:
        args = parser.parse_args(_normalize_argv(raw_argv))
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) else 1

    if args.command == "mcp":
        return mcp_main()

    try:
        if args.command == "usl":
            if args.input:
                payload = _load_json(args.input)
                pts = [(float(p[0]), float(p[1])) for p in payload["points"]]
            elif args.points:
                pts = _parse_points(args.points)
            else:
                raise ValueError("Provide --points or --input")
            res = fit_usl(pts, normalize=not args.no_normalize, prefer_rust=not args.python_only)
            print(json.dumps(res.to_dict(), indent=2))
            return 0

        if args.command == "liebig":
            if args.input:
                payload = _load_json(args.input)
                res_map = {
                    str(k): (float(v[0]), float(v[1])) for k, v in payload["resources"].items()
                }
            elif args.resources:
                res_map = _parse_resources(args.resources)
            else:
                raise ValueError("Provide --resources or --input")
            print(json.dumps(solve_liebig_minimum(res_map).to_dict(), indent=2))
            return 0

        if args.command == "thermal":
            if args.input:
                payload = _load_json(args.input)
                ev = [(str(e[0]), int(e[1]), float(e[2])) for e in payload["file_events"]]
            elif args.events:
                ev = _parse_events(args.events)
            else:
                raise ValueError("Provide --events or --input")
            print(json.dumps(score_debye_heat(ev).to_dict(), indent=2))
            return 0

        if args.command == "audit":
            payload = _load_json(args.input)
            report = analyze_scalability(
                usl_points=(
                    [(float(p[0]), float(p[1])) for p in payload["usl_points"]]
                    if "usl_points" in payload
                    else None
                ),
                resources=(
                    {str(k): (float(v[0]), float(v[1])) for k, v in payload["resources"].items()}
                    if "resources" in payload
                    else None
                ),
                plateau_series=(
                    [(float(p[0]), float(p[1])) for p in payload["plateau_series"]]
                    if "plateau_series" in payload
                    else None
                ),
                file_events=(
                    [(str(e[0]), int(e[1]), float(e[2])) for e in payload["file_events"]]
                    if "file_events" in payload
                    else None
                ),
                creep_snapshots=(
                    [(str(s[0]), float(s[1]), float(s[2])) for s in payload["creep_snapshots"]]
                    if "creep_snapshots" in payload
                    else None
                ),
                critical_milestones=(
                    [(int(m[0]), int(m[1]), int(m[2])) for m in payload["critical_milestones"]]
                    if "critical_milestones" in payload
                    else None
                ),
            )
            print(json.dumps(report.to_dict(), indent=2))
            return 0
    except (OSError, KeyError, ValueError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
