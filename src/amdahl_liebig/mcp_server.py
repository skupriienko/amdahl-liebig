"""Zero-dependency Stdio JSON-RPC 2.0 MCP server for amdahl-liebig."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from amdahl_liebig.analyzer import analyze_scalability
from amdahl_liebig.liebig import detect_plateau, solve_liebig_minimum
from amdahl_liebig.rust_core.worker import fit_usl
from amdahl_liebig.thermal import audit_critical_period, score_debye_heat

MAX_MCP_CHARS = 8000
PROTOCOL_VERSION = "2024-11-05"

TOOLS: list[dict[str, Any]] = [
    {
        "name": "scalability_fit_usl",
        "description": "Fit Gunther USL and Amdahl's Law from (N, C) throughput observations.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "points": {"type": "array", "items": {"type": "array"}},
                "normalize": {"type": "boolean", "default": True},
            },
            "required": ["points"],
        },
    },
    {
        "name": "scalability_liebig_minimum",
        "description": "Solve Liebig's Law of the Minimum across resource staves.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "resources": {"type": "object"},
            },
            "required": ["resources"],
        },
    },
    {
        "name": "scalability_plateau",
        "description": "Detect S-curve diminishing-returns plateau along (x, y) series.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "series": {"type": "array", "items": {"type": "array"}},
                "threshold": {"type": "number", "default": 0.05},
                "window": {"type": "integer", "default": 2},
            },
            "required": ["series"],
        },
    },
    {
        "name": "scalability_debye_heat",
        "description": (
            "Score file-contention thermal saturation using the Debye specific-heat model."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "file_events": {"type": "array", "items": {"type": "array"}},
                "debye_threshold": {"type": "number", "default": 0.65},
            },
            "required": ["file_events"],
        },
    },
    {
        "name": "scalability_critical_period",
        "description": "Audit early architectural lock-in vs remaining plasticity.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "milestones": {"type": "array", "items": {"type": "array"}},
                "early_window_ratio": {"type": "number", "default": 0.25},
            },
            "required": ["milestones"],
        },
    },
    {
        "name": "scalability_report",
        "description": "Generate a combined multi-law scalability report.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "usl_points": {"type": "array"},
                "resources": {"type": "object"},
                "plateau_series": {"type": "array"},
                "file_events": {"type": "array"},
                "creep_snapshots": {"type": "array"},
                "critical_milestones": {"type": "array"},
            },
        },
    },
]


def _truncate_text(text: str) -> str:
    if len(text) <= MAX_MCP_CHARS:
        return text
    suffix = "\n... [truncated]"
    return text[: MAX_MCP_CHARS - len(suffix)] + suffix


def _dispatch_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "scalability_fit_usl":
        pts = [(float(p[0]), float(p[1])) for p in args["points"]]
        normalize = bool(args.get("normalize", True))
        return fit_usl(pts, normalize=normalize).to_dict()

    if name == "scalability_liebig_minimum":
        res = {str(k): (float(v[0]), float(v[1])) for k, v in args["resources"].items()}
        return solve_liebig_minimum(res).to_dict()

    if name == "scalability_plateau":
        series = [(float(p[0]), float(p[1])) for p in args["series"]]
        threshold = float(args.get("threshold", 0.05))
        window = int(args.get("window", 2))
        return detect_plateau(series, threshold=threshold, window=window).to_dict()

    if name == "scalability_debye_heat":
        events = [(str(e[0]), int(e[1]), float(e[2])) for e in args["file_events"]]
        debye_threshold = float(args.get("debye_threshold", 0.65))
        return score_debye_heat(events, debye_threshold=debye_threshold).to_dict()

    if name == "scalability_critical_period":
        milestones = [(int(m[0]), int(m[1]), int(m[2])) for m in args["milestones"]]
        ratio = float(args.get("early_window_ratio", 0.25))
        return audit_critical_period(milestones, early_window_ratio=ratio).to_dict()

    if name == "scalability_report":
        report = analyze_scalability(
            usl_points=(
                [(float(p[0]), float(p[1])) for p in args["usl_points"]]
                if "usl_points" in args and args["usl_points"] is not None
                else None
            ),
            resources=(
                {str(k): (float(v[0]), float(v[1])) for k, v in args["resources"].items()}
                if "resources" in args and args["resources"] is not None
                else None
            ),
            plateau_series=(
                [(float(p[0]), float(p[1])) for p in args["plateau_series"]]
                if "plateau_series" in args and args["plateau_series"] is not None
                else None
            ),
            file_events=(
                [(str(e[0]), int(e[1]), float(e[2])) for e in args["file_events"]]
                if "file_events" in args and args["file_events"] is not None
                else None
            ),
            creep_snapshots=(
                [(str(s[0]), float(s[1]), float(s[2])) for s in args["creep_snapshots"]]
                if "creep_snapshots" in args and args["creep_snapshots"] is not None
                else None
            ),
            critical_milestones=(
                [(int(m[0]), int(m[1]), int(m[2])) for m in args["critical_milestones"]]
                if "critical_milestones" in args and args["critical_milestones"] is not None
                else None
            ),
        )
        return report.to_dict()

    raise ValueError(f"Unknown tool: {name}")


def handle_rpc_request(request: dict[str, Any]) -> dict[str, Any] | None:
    """Process a single JSON-RPC 2.0 request and return a response or None for notifications."""
    req_id = request.get("id")
    method = request.get("method", "")
    params = request.get("params") or {}

    if method == "notifications/initialized":
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "amdahl-liebig-mcp", "version": "1.0.0"},
            },
        }

    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}

    if method == "tools/call":
        tool_name = str(params.get("name", ""))
        tool_args = params.get("arguments") or {}
        try:
            payload = _dispatch_tool(tool_name, tool_args)
            text = _truncate_text(json.dumps(payload, indent=2))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": text}],
                    "isError": False,
                },
            }
        except (KeyError, TypeError, ValueError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": _truncate_text(str(exc))}],
                    "isError": True,
                },
            }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def serve_stdio(stdin: TextIO = sys.stdin, stdout: TextIO = sys.stdout) -> int:
    """Run the line-delimited JSON-RPC 2.0 MCP loop until EOF."""
    for raw_line in stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError as exc:
            err_resp = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse error: {exc}"},
            }
            stdout.write(json.dumps(err_resp) + "\n")
            stdout.flush()
            continue

        resp = handle_rpc_request(req)
        if resp is not None:
            stdout.write(json.dumps(resp) + "\n")
            stdout.flush()
    return 0


def main() -> int:
    """Entry point for amdahl-liebig-mcp."""
    return serve_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
