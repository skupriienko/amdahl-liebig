"""Integration tests for Rust/Python parity, CLI, and MCP server."""

from __future__ import annotations

import io
import json
from pathlib import Path

from amdahl_liebig import cli, fit_usl, fit_usl_python, get_worker_backend, predict_usl
from amdahl_liebig.mcp_server import MAX_MCP_CHARS, handle_rpc_request, serve_stdio


def test_rust_and_python_parity() -> None:
    pts = [(float(n), predict_usl(float(n), 0.03, 0.0025)) for n in (1, 2, 4, 8, 16, 32)]
    py_fit = fit_usl_python(pts)
    rust_fit = fit_usl(pts, prefer_rust=True)
    if get_worker_backend() == "rust":
        assert rust_fit.backend == "rust"
    assert abs(rust_fit.alpha - py_fit.alpha) < 1e-9
    assert abs(rust_fit.beta - py_fit.beta) < 1e-9
    assert rust_fit.n_max is not None and py_fit.n_max is not None
    assert abs(rust_fit.n_max - py_fit.n_max) < 1e-6


def test_cli_usl_liebig_thermal_and_audit(tmp_path: Path, capsys: object) -> None:
    assert cli.main(["usl", "--points", "1:100,2:185,4:320,8:480,16:510"]) == 0
    assert cli.main(["liebig", "--resources", "cpu=64:2,io=1000:50,review=12:1"]) == 0
    assert cli.main(["thermal", "--events", "core.py:20:400,util.py:2:10"]) == 0

    payload_file = tmp_path / "audit.json"
    payload_file.write_text(
        json.dumps(
            {
                "usl_points": [[1, 100], [2, 185], [4, 320], [8, 480], [16, 510]],
                "resources": {"cpu": [64, 2], "token_quota": [200000, 8000]},
                "plateau_series": [[1, 10], [2, 50], [3, 52], [4, 52.5]],
                "file_events": [["core.py", 20, 400.0], ["util.py", 2, 10.0]],
                "creep_snapshots": [["c1", 10, 5], ["c2", 11, 5.5], ["c3", 12.5, 6.2]],
                "critical_milestones": [[0, 15, 20], [10, 17, 20], [40, 18, 20]],
            }
        ),
        encoding="utf-8",
    )
    assert cli.main(["audit", "--input", str(payload_file)]) == 0


def test_mcp_server_protocol_and_tools() -> None:
    init_resp = handle_rpc_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert init_resp is not None
    assert init_resp["result"]["serverInfo"]["name"] == "amdahl-liebig-mcp"

    list_resp = handle_rpc_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert list_resp is not None
    tool_names = [t["name"] for t in list_resp["result"]["tools"]]
    assert len(tool_names) == 6
    assert "scalability_fit_usl" in tool_names
    assert "scalability_report" in tool_names

    call_resp = handle_rpc_request(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "scalability_report",
                "arguments": {
                    "usl_points": [[1, 100], [2, 185], [4, 320], [8, 480]],
                    "resources": {"cpu": [64, 2], "review": [12, 1]},
                },
            },
        }
    )
    assert call_resp is not None
    assert call_resp["result"]["isError"] is False
    text = call_resp["result"]["content"][0]["text"]
    assert len(text) <= MAX_MCP_CHARS

    stdin = io.StringIO(json.dumps({"jsonrpc": "2.0", "id": 4, "method": "ping"}) + "\n")
    stdout = io.StringIO()
    assert serve_stdio(stdin=stdin, stdout=stdout) == 0
    assert json.loads(stdout.getvalue().strip())["id"] == 4
