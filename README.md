# stigmergy-guard

[![CI](https://github.com/skupriienko/stigmergy-guard/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/stigmergy-guard/actions/workflows/ci.yml)
![Version 1.0.1](https://img.shields.io/badge/version-1.0.1-blue.svg)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)
![Safe Rust](https://img.shields.io/badge/rust-forbid(unsafe__code)-orange.svg)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)
![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg)
![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg)

> Catch silent agent deadlocks, stale scratch bloat, token spikes, and destructive commands before they wreck production—backed by a Pure Safe Rust core, CLI, and MCP server.

## The Problem
Autonomous agent swarms and long-running pipelines rarely crash loudly; they stall on silent coordination deadlocks, accumulate expired scratch files, burn tokens in retry loops, or run destructive shell commands. `stigmergy-guard` provides deterministic runtime hygiene checks with zero runtime dependencies and a `#![forbid(unsafe_code)]` Rust worker.

## Installation

```bash
pip install "git+https://github.com/skupriienko/stigmergy-guard.git"

# Optional: build the Pure Safe Rust worker (falls back to pure Python automatically)
cargo build --manifest-path rust/Cargo.toml --release
```

## Quickstart

Overview of this section for `stigmergy-guard`.

### CLI

Available subcommands: `deadlocks`, `apoptosis`, `spikes`, `negativa`, `scan-fs`, `audit`, `verify-license`, `benchmark`, `mcp`.

```bash
stigmergy-guard negativa "rm -rf /tmp/foo" --json
stigmergy-guard scan-fs ./scratch
stigmergy-guard benchmark
```

## Python API Quickstart

```python
from stigmergy_guard import (
    classify_bash_negativa,
    detect_luhmann_log_spikes,
    detect_stigmergy_deadlocks,
)

deadlocks = detect_stigmergy_deadlocks(
    [{"id": "worker-a", "last_mtime": 1000.0, "status": "running"}], now_ts=1200.0
)
spikes = detect_luhmann_log_spikes([10.0, 12.0, 11.0, 9.5, 11.0, 180.0], window=5, z_threshold=2.0)
verdict = classify_bash_negativa("rm -rf /var/log/app")
```

See [`examples/quickstart.py`](examples/quickstart.py) for a runnable end-to-end script.

## MCP Server Configuration

```json
{
  "mcpServers": {
    "stigmergy-guard": {
      "command": "stigmergy-guard-mcp",
      "args": []
    }
  }
}
```

Exposed MCP tools: `stig_detect_deadlocks`, `stig_sweep_apoptosis`, `stig_detect_spikes`, `stig_classify_negativa`, `stig_scan_fs_apoptosis`, `stig_audit_bundle`, `stig_verify_license`, `stig_benchmark`.

## Technical Architecture & Specialist Reference

- **`src/stigmergy_guard/engine.py` & `models.py`**: Composite runtime guard (`detect_stigmergy_deadlocks`, `sweep_apoptosis_ttl`, `detect_luhmann_log_spikes`, `classify_bash_negativa`, `scan_filesystem_apoptosis`, `audit_guard_bundle`).
- **`src/stigmergy_guard/rust_core/` & `rust/`**: `#![forbid(unsafe_code)]` Pure Safe Rust stdio worker (`stigmergy_guard_core`) with exact pure-Python fallback parity.
- **`src/stigmergy_guard/cli.py` & `mcp_server.py`**: 9-subcommand CLI and stdio JSON-RPC 2.0 MCP server (`protocolVersion: 2026-07-28`).
- **`src/stigmergy_guard/license_guard.py`**: Offline/online HMAC-SHA256 license token verification.
- Full specification: [`docs/spec.md`](docs/spec.md).

## Competitive Comparison Matrix

| Capability | `stigmergy-guard` | Heavyweight SaaS / Platform | Ad-Hoc Scripts | Manual Process |
| :--- | :--- | :--- | :--- | :--- |
| Deterministic local execution | Yes | Cloud-dependent | Fragile | N/A |
| Zero cloud lock-in | Yes | Vendor lock-in | Local only | N/A |
| CLI & MCP stdio integration | Built-in | REST API / plugins | Custom wrapper | None |
| Auditability & reproducibility | High (pure JSON I/O) | Opaque state | Variable | Low |
| Setup overhead | Minimal (`pip install -e .`) | High | Medium | None |

## When NOT to Use

- Do not use `stigmergy-guard` as a kernel-level sandbox or container isolation boundary (`seccomp`/`AppArmor`); `negativa` is a pre-execution command classifier, not an OS syscall filter.
- Do not use it as a distributed tracing backend or log aggregator; it evaluates local snapshots and sliding numeric windows.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

Dual-licensed under **Apache-2.0** for open-source and **Community Seed** usage (`< 200` employees and `< $10M` annual revenue), and a commercial license for larger organizations. See [`LICENSE`](LICENSE) and [`LICENSE-COMMERCIAL.md`](LICENSE-COMMERCIAL.md) for details.
