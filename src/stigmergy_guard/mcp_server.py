"""Zero-dependency Stdio JSON-RPC 2.0 MCP Server (protocolVersion 2026-07-28) for stigmergy-guard."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, TextIO

from .engine import (
    audit_guard_bundle,
    classify_bash_negativa,
    detect_luhmann_log_spikes,
    detect_stigmergy_deadlocks,
    scan_filesystem_apoptosis,
    sweep_apoptosis_ttl,
)
from .license_guard import verify_license_token
from .rust_core import benchmark_backends

SERVER_NAME = "stigmergy-guard-mcp"
SERVER_VERSION = "1.0.0"
PROTOCOL_VERSION = "2026-07-28"
MAX_STDIN_LINE_BYTES = 4_194_304

TOOLS: list[dict[str, Any]] = [
    {
        "name": "stig_detect_deadlocks",
        "description": "Evaluate worker/daemon health via mtime velocity to catch zombie deadlocks.",
        "inputSchema": {
            "type": "object",
            "required": ["workers"],
            "properties": {
                "workers": {"type": "array"},
                "now_ts": {"type": "number"},
                "stall_threshold_sec": {"type": "number"},
            },
        },
    },
    {
        "name": "stig_sweep_apoptosis",
        "description": "Sweep expired feature flags, temp tokens, and stale resources.",
        "inputSchema": {
            "type": "object",
            "required": ["resources"],
            "properties": {"resources": {"type": "array"}, "now_ts": {"type": "number"}},
        },
    },
    {
        "name": "stig_detect_spikes",
        "description": "Detect rolling Z-score structural log-rate anomalies.",
        "inputSchema": {
            "type": "object",
            "required": ["rates"],
            "properties": {
                "rates": {"type": "array"},
                "window": {"type": "integer"},
                "z_threshold": {"type": "number"},
            },
        },
    },
    {
        "name": "stig_classify_negativa",
        "description": "Classify destructive bash/SQL/git commands and score blast radius.",
        "inputSchema": {
            "type": "object",
            "required": ["command"],
            "properties": {"command": {"type": "string"}},
        },
    },
    {
        "name": "stig_scan_fs_apoptosis",
        "description": "Scan a local directory tree for stale TTL files.",
        "inputSchema": {
            "type": "object",
            "properties": {"path": {"type": "string"}, "ttl_seconds": {"type": "number"}},
        },
    },
    {
        "name": "stig_audit_bundle",
        "description": "Run full 4-check immunoreactive guard bundle audit.",
        "inputSchema": {
            "type": "object",
            "required": ["bundle"],
            "properties": {"bundle": {"type": "object"}},
        },
    },
    {
        "name": "stig_verify_license",
        "description": "Verify Community Seed or commercial license token.",
        "inputSchema": {"type": "object", "properties": {"token": {"type": "string"}}},
    },
    {
        "name": "stig_benchmark",
        "description": "Benchmark Python fallback vs Pure Safe Rust worker.",
        "inputSchema": {"type": "object", "properties": {"iterations": {"type": "integer"}}},
    },
]


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "stig_detect_deadlocks":
        return detect_stigmergy_deadlocks(
            args["workers"],
            now_ts=args.get("now_ts"),
            stall_threshold_sec=float(args.get("stall_threshold_sec", 60.0)),
        )
    if name == "stig_sweep_apoptosis":
        return sweep_apoptosis_ttl(args["resources"], now_ts=float(args.get("now_ts", 0.0)))
    if name == "stig_detect_spikes":
        return detect_luhmann_log_spikes(
            args["rates"],
            window=int(args.get("window", 5)),
            z_threshold=float(args.get("z_threshold", 2.5)),
        )
    if name == "stig_classify_negativa":
        return classify_bash_negativa(str(args["command"]))
    if name == "stig_scan_fs_apoptosis":
        return scan_filesystem_apoptosis(
            Path(str(args.get("path", "."))),
            ttl_seconds=float(args.get("ttl_seconds", 86400.0)),
        )
    if name == "stig_audit_bundle":
        return audit_guard_bundle(args["bundle"])
    if name == "stig_verify_license":
        return verify_license_token(args.get("token"))
    if name == "stig_benchmark":
        return benchmark_backends(int(args.get("iterations", 200)))
    raise KeyError(f"Unknown tool {name!r}")


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params") or {}
        try:
            payload = _call_tool(str(params.get("name", "")), dict(params.get("arguments") or {}))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload)}],
                    "isError": False,
                },
            }
        except (KeyError, TypeError, ValueError, OSError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_stdio_server(stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for line in in_stream:
        if len(line.encode("utf-8")) > MAX_STDIN_LINE_BYTES:
            resp: dict[str, Any] | None = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Request line exceeds 4 MiB guard"},
            }
        else:
            raw = line.strip()
            if not raw:
                continue
            try:
                req = json.loads(raw)
                resp = handle_rpc_request(req)
            except json.JSONDecodeError as exc:
                resp = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": str(exc)},
                }
        if resp is not None:
            out_stream.write(json.dumps(resp) + "\n")
            out_stream.flush()


def main() -> None:
    run_stdio_server()


if __name__ == "__main__":
    main()
