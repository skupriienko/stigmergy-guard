# stigmergy-immunoreactive-guard

[![CI](https://github.com/skupriienko/stigmergy-immunoreactive-guard/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/stigmergy-immunoreactive-guard/actions/workflows/ci.yml) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg) ![Rust Core](https://img.shields.io/badge/rust-pure%20safe%20core-orange.svg)

Zero-dependency agent deadlock detector, stale-artifact apoptosis sweeper, token-spike guard, and negative-constraint classifier with Pure Safe Rust core.

## Why It Exists & Architecture

Autonomous agent swarms and long-running pipelines fail silently via coordination deadlocks, stale scratch bloat, runaway token spikes, and violated negative constraints. `stigmergy-immunoreactive-guard` provides fast, deterministic runtime hygiene checks backed by a `#![forbid(unsafe_code)]` Rust worker and pure-Python fallback.

### Module Layout

- `guard.py` — Composite bundle auditor for deadlocks, apoptosis sweeps, spike detection, and negative-constraint classification.
- `rust_core/` — Pure Safe Rust stdio worker with exact pure-Python fallback parity.
- `cli.py` & `mcp_server.py` — 9-subcommand CLI and stdio JSON-RPC 2.0 MCP server.
- `license_guard.py` — Commercial license token verification.

## Installation

```bash
pip install "git+https://github.com/skupriienko/stigmergy-immunoreactive-guard.git"
```

Optional Pure Safe Rust worker build (falls back to exact-parity pure Python automatically if not built):

```bash
cargo build --manifest-path rust/Cargo.toml --release
```

## Quickstart

### CLI

```bash
stigmergy-immunoreactive-guard deadlocks --input graph.json
stigmergy-immunoreactive-guard scan-fs --path ./scratch
stigmergy-immunoreactive-guard benchmark
```

Available CLI subcommands: `deadlocks`, `apoptosis`, `spikes`, `negativa`, `scan-fs`, `audit`, `verify-license`, `benchmark`, `mcp`.

### Python API

```python
from stigmergy_immunoreactive_guard.guard import detect_deadlocks, detect_spikes

print(detect_deadlocks([{"agent": "a", "waiting_on": "b"}, {"agent": "b", "waiting_on": "a"}]))
print(detect_spikes([100, 120, 110, 9500]))
```

### MCP Server (Stdio JSON-RPC 2.0)

```json
{
  "mcpServers": {
    "stigmergy-immunoreactive-guard": {
      "command": "stigmergy-immunoreactive-guard-mcp",
      "args": []
    }
  }
}
```

Exposed MCP tools: `stig_detect_deadlocks`, `stig_sweep_apoptosis`, `stig_detect_spikes`, `stig_classify_negativa`, `stig_scan_fs_apoptosis`, `stig_audit_bundle`, `stig_verify_license`, `stig_benchmark`.

All MCP tools communicate over newline-delimited JSON-RPC 2.0 on `stdio` with deterministic outputs and zero external network calls.

## Development & Verification

```bash
pytest -q
cargo test --manifest-path rust/Cargo.toml -q
```

See [SECURITY.md](SECURITY.md) for vulnerability reporting.

## License

Dual-licensed under **Apache-2.0** for open-source and **Community Seed** usage (`< 200` employees and `< $10M` annual revenue), and a commercial license for larger organizations. See [LICENSE](LICENSE) and [LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md) for details.
