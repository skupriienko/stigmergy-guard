"""Integration tests for CLI (9 commands), MCP server (8 tools), and Rust worker."""

from __future__ import annotations

import json
from pathlib import Path

from stigmergy_guard import cli, using_rust_backend
from stigmergy_guard.mcp_server import PROTOCOL_VERSION, TOOLS, handle_rpc_request


def test_rust_worker_binary_is_available() -> None:
    assert using_rust_backend() is True


def test_cli_all_commands(tmp_path: Path) -> None:
    w_file = tmp_path / "workers.json"
    w_file.write_text(
        json.dumps(
            {
                "now_ts": 200.0,
                "workers": [{"worker_id": "w1", "pid_alive": True, "last_mtime": 100.0}],
            }
        ),
        encoding="utf-8",
    )
    assert cli.main(["deadlocks", str(w_file), "--json"]) == 0

    a_file = tmp_path / "resources.json"
    a_file.write_text(
        json.dumps(
            {
                "now_ts": 500.0,
                "resources": [{"resource_id": "f1", "created_ts": 100.0, "ttl_seconds": 300.0}],
            }
        ),
        encoding="utf-8",
    )
    assert cli.main(["apoptosis", str(a_file), "--json"]) == 0

    s_file = tmp_path / "rates.json"
    s_file.write_text(json.dumps({"rates": [10.0, 10.0, 10.0, 10.0, 10.0, 50.0]}), encoding="utf-8")
    assert cli.main(["spikes", str(s_file), "--json"]) == 0

    assert cli.main(["negativa", "rm -rf /", "--json"]) == 0
    assert cli.main(["scan-fs", str(tmp_path), "--json"]) == 0

    aud_file = tmp_path / "audit.json"
    aud_file.write_text(
        json.dumps(
            {
                "now_ts": 200.0,
                "workers": [],
                "resources": [],
                "rates": [1.0, 1.0],
                "command": "echo hi",
            }
        ),
        encoding="utf-8",
    )
    assert cli.main(["audit", str(aud_file), "--json"]) == 0
    assert cli.main(["verify-license", "--json"]) == 0
    assert cli.main(["benchmark", "--iterations", "5", "--json"]) == 0


def test_mcp_initialize_and_eight_tools(tmp_path: Path) -> None:
    init_resp = handle_rpc_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert init_resp is not None
    assert init_resp["result"]["protocolVersion"] == PROTOCOL_VERSION

    list_resp = handle_rpc_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert list_resp is not None
    assert len(list_resp["result"]["tools"]) == 8
    assert len(TOOLS) == 8

    calls = [
        ("stig_detect_deadlocks", {"workers": []}),
        ("stig_sweep_apoptosis", {"resources": []}),
        ("stig_detect_spikes", {"rates": [1.0, 1.0]}),
        ("stig_classify_negativa", {"command": "echo ok"}),
        ("stig_scan_fs_apoptosis", {"path": str(tmp_path)}),
        (
            "stig_audit_bundle",
            {"bundle": {"workers": [], "resources": [], "rates": [], "command": "echo ok"}},
        ),
        ("stig_verify_license", {}),
        ("stig_benchmark", {"iterations": 5}),
    ]
    for idx, (tool_name, args) in enumerate(calls, start=10):
        resp = handle_rpc_request(
            {
                "jsonrpc": "2.0",
                "id": idx,
                "method": "tools/call",
                "params": {"name": tool_name, "arguments": args},
            }
        )
        assert resp is not None
        assert resp["result"]["isError"] is False
