# stigmergy-immunoreactive-guard

Zero-dependency stigmergy mtime-velocity deadlock detector, apoptosis TTL sweeper, Luhmann rolling Z-score log-spike detector, and Via-Negativa destructive command interceptor with a Pure Safe Rust core (`#![forbid(unsafe_code)]`), Python fallback parity, 9-command CLI, and stdio MCP server (`protocolVersion: 2026-07-28`).

## Core Capabilities

1. **Stigmergy Deadlock Detector (`detect_stigmergy_deadlocks`)**: Evaluates worker/daemon health via artifact and log progress-trace `mtime` velocity rather than naive PID liveness, catching zombie loops.
2. **Apoptosis TTL Sweeper (`sweep_apoptosis_ttl`)**: Programmed self-decommissioning scanner for expired feature flags, temporary tokens, and stale resources.
3. **Luhmann Log-Spike Detector (`detect_luhmann_log_spikes`)**: Rolling Z-score structural log-rate anomaly detector.
4. **Via-Negativa Command Classifier (`classify_bash_negativa`)**: Destructive command interceptor and blast-radius scorer.

## Architecture

- **Pure Safe Rust Worker (`rust/`)**: `stigmergy-guard-worker` with `#![forbid(unsafe_code)]` and zero external crates.
- **Python Package (`src/stigmergy_immunoreactive_guard/`)**: Exact fallback parity (`STIGMERGY_DISABLE_RUST=1` forces pure Python), HMAC-SHA256 `license_guard.py`, 9-command CLI (`cli.py`), and 8-tool stdio JSON-RPC 2.0 MCP server (`mcp_server.py`, 4 MiB line guard).
- **5-Tier Tests (`tests/`)**: `unit`, `property`, `mutation`, `fuzz`, and `integration`.

## License

Apache-2.0 open-source core ([LICENSE](LICENSE), [NOTICE](NOTICE)) with commercial team/enterprise tier ([LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md)).
