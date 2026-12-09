"""Fuzz-style adversarial input tests for parsers, USL fitter, and MCP server."""

from __future__ import annotations

import io
import json
import random

from amdahl_liebig import cli
from amdahl_liebig.mcp_server import handle_rpc_request, serve_stdio


def test_fuzz_malformed_cli_inputs() -> None:
    rng = random.Random(42)  # noqa: S311
    for _ in range(25):
        bad_points = f"{rng.randint(-5, 0)}:{rng.uniform(-10, 0)},1:10"
        rc = cli.main(["usl", "--points", bad_points])
        assert rc == 2


def test_fuzz_mcp_invalid_json_and_unknown_tools() -> None:
    stdin = io.StringIO("{not-valid-json\n\n")
    stdout = io.StringIO()
    assert serve_stdio(stdin=stdin, stdout=stdout) == 0
    resp = json.loads(stdout.getvalue().strip())
    assert resp["error"]["code"] == -32700

    unknown = handle_rpc_request(
        {
            "jsonrpc": "2.0",
            "id": 99,
            "method": "tools/call",
            "params": {"name": "nonexistent_tool", "arguments": {}},
        }
    )
    assert unknown is not None
    assert unknown["result"]["isError"] is True
