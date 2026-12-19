"""Command-line interface for stigmergy-guard (9 subcommands)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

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


def _read_json_input(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _emit(data: Any, *, as_json: bool = True) -> None:
    if as_json:
        print(json.dumps(data, indent=2))
    else:
        for k, v in data.items():
            print(f"{k}: {v}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="stigmergy-guard",
        description="Stigmergy deadlock detector, apoptosis TTL sweeper, Luhmann log-spike detector, and Via-Negativa guard.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_dead = sub.add_parser("deadlocks", help="Detect zombie worker deadlocks via mtime velocity")
    p_dead.add_argument("input_json", type=Path)
    p_dead.add_argument("--stall-threshold", type=float, default=60.0)
    p_dead.add_argument("--json", action="store_true")

    p_apo = sub.add_parser("apoptosis", help="Sweep expired TTL resources from JSON")
    p_apo.add_argument("input_json", type=Path)
    p_apo.add_argument("--now-ts", type=float, default=0.0)
    p_apo.add_argument("--json", action="store_true")

    p_spk = sub.add_parser("spikes", help="Detect rolling Z-score log-rate spikes from JSON")
    p_spk.add_argument("input_json", type=Path)
    p_spk.add_argument("--window", type=int, default=5)
    p_spk.add_argument("--z-threshold", type=float, default=2.5)
    p_spk.add_argument("--json", action="store_true")

    p_neg = sub.add_parser("negativa", help="Classify destructive bash/SQL/git commands")
    p_neg.add_argument("bash_cmd", type=str)
    p_neg.add_argument("--json", action="store_true")

    p_fs = sub.add_parser("scan-fs", help="Scan a directory tree for stale TTL files")
    p_fs.add_argument("path", type=Path, default=Path("."), nargs="?")
    p_fs.add_argument("--ttl-seconds", type=float, default=86400.0)
    p_fs.add_argument("--json", action="store_true")

    p_aud = sub.add_parser("audit", help="Run full 4-check immunoreactive guard bundle audit")
    p_aud.add_argument("input_json", type=Path)
    p_aud.add_argument("--json", action="store_true")

    p_lic = sub.add_parser(
        "verify-license", help="Verify Community Seed or Commercial license token"
    )
    p_lic.add_argument("--token", default=None)
    p_lic.add_argument("--json", action="store_true")

    p_bench = sub.add_parser("benchmark", help="Benchmark Python fallback vs Pure Safe Rust worker")
    p_bench.add_argument("--iterations", type=int, default=200)
    p_bench.add_argument("--json", action="store_true")

    sub.add_parser("mcp", help="Run stdio JSON-RPC 2.0 MCP server (2026-07-28)")

    args = parser.parse_args(argv)
    if args.command == "deadlocks":
        payload = _read_json_input(args.input_json)
        workers = payload["workers"] if isinstance(payload, dict) else payload
        now_ts = payload.get("now_ts") if isinstance(payload, dict) else None
        thresh = (
            float(payload.get("stall_threshold_sec", args.stall_threshold))
            if isinstance(payload, dict)
            else args.stall_threshold
        )
        _emit(
            detect_stigmergy_deadlocks(workers, now_ts=now_ts, stall_threshold_sec=thresh),
            as_json=True,
        )
        return 0
    if args.command == "apoptosis":
        payload = _read_json_input(args.input_json)
        resources = payload["resources"] if isinstance(payload, dict) else payload
        now_ts = (
            float(payload.get("now_ts", args.now_ts)) if isinstance(payload, dict) else args.now_ts
        )
        _emit(sweep_apoptosis_ttl(resources, now_ts=now_ts), as_json=True)
        return 0
    if args.command == "spikes":
        payload = _read_json_input(args.input_json)
        rates = payload["rates"] if isinstance(payload, dict) else payload
        win = int(payload.get("window", args.window)) if isinstance(payload, dict) else args.window
        z_t = (
            float(payload.get("z_threshold", args.z_threshold))
            if isinstance(payload, dict)
            else args.z_threshold
        )
        _emit(detect_luhmann_log_spikes(rates, window=win, z_threshold=z_t), as_json=True)
        return 0
    if args.command == "negativa":
        _emit(classify_bash_negativa(args.bash_cmd), as_json=True)
        return 0
    if args.command == "scan-fs":
        _emit(scan_filesystem_apoptosis(args.path, ttl_seconds=args.ttl_seconds), as_json=True)
        return 0
    if args.command == "audit":
        payload = _read_json_input(args.input_json)
        _emit(audit_guard_bundle(payload), as_json=True)
        return 0
    if args.command == "verify-license":
        _emit(verify_license_token(args.token), as_json=True)
        return 0
    if args.command == "benchmark":
        _emit(benchmark_backends(args.iterations), as_json=True)
        return 0
    if args.command == "mcp":
        from .mcp_server import run_stdio_server

        run_stdio_server()
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
