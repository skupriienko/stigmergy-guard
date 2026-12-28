# Architecture: `stigmergy-guard` (v1.0.2)

`stigmergy-guard` catches silent **agent deadlocks**, **stale scratch bloat**, **token/log spikes**, and **destructive bash commands** before they wreck production. It combines zero-dependency Python (`>=3.10`) with a **`#![forbid(unsafe_code)]` Pure Safe Rust stdio worker (`stigmergy_guard_core`)**, exact pure-Python fallback parity, a 9-subcommand CLI, and an 8-tool Stdio MCP server (`protocolVersion: 2026-07-28`).

## System Pipeline (ASCII Architecture)

```text
+-----------------------------------------------------------------------+
|  Entrypoints: CLI (`stigmergy-guard` | legacy alias) | 8-Tool MCP     |
+-----------------------------------------------------------------------+
                                   |
                                   v
+-----------------------------------------------------------------------+
|  Plane 1: Runtime Hygiene Engine (`src/stigmergy_guard/engine.py`)    |
|    - `detect_stigmergy_deadlocks`  : stale `last_mtime` worker stalls |
|    - `sweep_apoptosis_ttl`         : TTL expiry for scratch artifacts |
|    - `detect_luhmann_log_spikes`   : sliding-window z-score spike det |
|    - `classify_bash_negativa`      : pre-exec destructive shell guard |
|    - `scan_filesystem_apoptosis`   : live filesystem TTL scanner      |
|    - `audit_guard_bundle`          : composite hygiene verdict        |
+-----------------------------------------------------------------------+
                                   |
                                   v
+-----------------------------------------------------------------------+
|  Plane 2: Dual-Backend Core (`rust_core/` & `rust/` | Python Parity)  |
|  - `#![forbid(unsafe_code)]` Pure Safe Rust stdio worker              |
|  - Exact pure-Python fallback parity when Rust binary is not built    |
+-----------------------------------------------------------------------+
                                   |
                                   v
+-----------------------------------------------------------------------+
|  Plane 3: License Guard & MCP (`license_guard.py` | `mcp_server.py`)  |
|  - 8 MCP tools + HMAC-SHA256 license verification                     |
+-----------------------------------------------------------------------+
```

## Module Layout & Real Symbols

| Module Path | Responsibility | Key Symbols / Contracts |
| :--- | :--- | :--- |
| `src/stigmergy_guard/engine.py` | Core hygiene & guard API | `detect_stigmergy_deadlocks`, `sweep_apoptosis_ttl`, `detect_luhmann_log_spikes`, `classify_bash_negativa`, `scan_filesystem_apoptosis`, `audit_guard_bundle` |
| `src/stigmergy_guard/models.py` | Typed result models | Structured deadlock, apoptosis, spike, and negativa verdicts |
| `src/stigmergy_guard/rust_core/` | Rust worker bridge & parity | Pure Safe Rust stdio worker (`stigmergy_guard_core`) + pure-Python fallback |
| `src/stigmergy_guard/cli.py` | CLI entrypoints (`stigmergy-guard`, `stigmergy-immunoreactive-guard`) | 9 subcommands (`deadlocks`, `apoptosis`, `spikes`, `negativa`, `scan-fs`, `audit`, `verify-license`, `benchmark`, `mcp`) |
| `src/stigmergy_guard/mcp_server.py` | Stdio MCP server (`stigmergy-guard-mcp`) | 8 tools (`stig_detect_deadlocks`, `stig_sweep_apoptosis`, `stig_detect_spikes`, `stig_classify_negativa`, `stig_scan_fs_apoptosis`, `stig_audit_bundle`, `stig_verify_license`, `stig_benchmark`) |
| `src/stigmergy_guard/license_guard.py` | Commercial license guard | Offline/online HMAC-SHA256 token verification |
| `rust/` | Pure Safe Rust crate | `stigmergy_guard_core` (`#![forbid(unsafe_code)]`) |

## Core Correctness Invariants

1. **Stigmergy Deadlock Detection:** Flags running workers whose `last_mtime` falls stale relative to `now_ts`.
2. **Sliding-Window Z-Score Spike Detection:** `detect_luhmann_log_spikes` isolates abrupt token/log surges using explicit `window` and `z_threshold` parameters.
3. **TTL Apoptosis Hygiene:** `sweep_apoptosis_ttl` and `scan_filesystem_apoptosis` identify expired scratch files deterministically.
4. **Pre-Execution Destructive Command Classifier:** `classify_bash_negativa` flags dangerous patterns (e.g., `rm -rf /var/log/app`) before execution.
5. **Pure Safe Rust Parity:** Native worker compiles under `#![forbid(unsafe_code)]` with automatic exact-parity pure-Python fallback.
6. **Zero Runtime Dependencies:** `dependencies = []` in `pyproject.toml`; pure stdlib Python `>=3.10`.

## End-to-End Execution Flow

1. **Collect Snapshot:** Receive worker timestamps, sliding numeric metric windows, scratch directory paths, or proposed bash commands.
2. **Dispatch Backend:** Route to `stigmergy_guard_core` Rust worker (if built) or pure-Python fallback.
3. **Evaluate Checks:** Run deadlock, TTL apoptosis, z-score spike, and bash negativa classifiers independently or via `audit_guard_bundle`.
4. **Emit Verdict:** Return deterministic JSON diagnostics or MCP tool response (`2026-07-28`).

## Typing, Quality & Verification Gates

- **Type Checking:** `mypy` (`python_version = "3.10"`, `warn_return_any = true`, `warn_unused_configs = true`).
- **Linting & Style:** `ruff` (`line-length = 100`, `target-version = "py310"`).
- **Testing Matrix:** `pytest -W error`, `hypothesis>=6.100.0`, and Rust unit tests.
- **Compatibility:** POSIX Linux & macOS, Python 3.10–3.13. Dual-licensed Apache-2.0 / Community Seed + `LICENSE-COMMERCIAL.md` + `NOTICE`.

## Performance & Resource Profile

| Check | Complexity | Backend | Network Egress |
| :--- | :---: | :---: | :---: |
| `deadlocks` | `O(w)` workers | Safe Rust / Python | None (0 bytes) |
| `spikes` | `O(n)` sliding window | Safe Rust / Python | None (0 bytes) |
| `negativa` | `O(c)` command length | Safe Rust / Python | None (0 bytes) |
| `scan-fs` / `apoptosis` | `O(f)` directory entries | Safe Rust / Python | None (0 bytes) |

## AIAG-VDA FMEA (Failure Modes & Effects Analysis)

| # | Failure Mode | Effect | S | O | D | RPN | Mitigation |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| 1 | `negativa` treated as OS syscall sandbox | Bypassed host isolation | 9 | 2 | 2 | 36 | Documented: pair with `seccomp`/Landlock/Seatbelt |
| 2 | Zero variance in flat metric window | Division by zero in z-score | 7 | 3 | 2 | 42 | Guard `std == 0` explicitly |
| 3 | Rust worker unbuilt in local env | Slower batch runs | 3 | 4 | 2 | 24 | Exact-parity pure-Python fallback |
| 4 | Clock skew between `last_mtime` & `now_ts` | False deadlock alert | 5 | 3 | 3 | 45 | Explicit `now_ts` input parameter |
| 5 | Aggressive TTL flags active scratch file | Premature cleanup warning | 6 | 3 | 3 | 54 | Read-only scan before sweep |
| 6 | Non-existent path in `scan-fs` | Unhandled traceback | 4 | 3 | 2 | 24 | Clean path guard & non-zero exit |
| 7 | Malformed JSON payload via MCP | Parse failure | 5 | 3 | 2 | 30 | Strict JSON-RPC 2.0 validation |

## Security & Operational Boundaries

- **Not a Kernel Sandbox:** `negativa` is a pre-execution command classifier, not an OS syscall filter (`seccomp`/`AppArmor`/`Landlock`/`Seatbelt`).
- **Not a Distributed Tracing Backend:** Evaluates local snapshots and sliding numeric windows.
- **Zero Egress:** Strictly local execution with zero cloud telemetry.

## Packaging & Aliases
- CLI: `stigmergy-guard` and `stigmergy-immunoreactive-guard` (9 subcommands).
- MCP: `stigmergy-guard-mcp` and `stigmergy-immunoreactive-guard-mcp` (8 tools, `2026-07-28`).
- Interactive Lab: `https://skupriienko.github.io/stigmergy-guard/`
- License: Apache-2.0 (`<200` employees & `<$10M` revenue Community Seed) + `LICENSE-COMMERCIAL.md`.

## Verification Summary
- `pytest -W error` covers Python API, CLI, and MCP contracts.
- `cargo test --manifest-path rust/Cargo.toml` verifies `stigmergy_guard_core`.
- `examples/quickstart.py` validates end-to-end execution.

## Compatibility Matrix
- Python `3.10`, `3.11`, `3.12`, `3.13` (POSIX Linux & macOS).
- Rust edition 2021 (`#![forbid(unsafe_code)]`).
- MCP `protocolVersion: 2026-07-28`.
