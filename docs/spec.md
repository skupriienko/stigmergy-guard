# stigmergy-guard Technical Specification

## Overview
`stigmergy-guard` (v1.0.1) is a zero-dependency runtime hygiene guard for autonomous agent swarms and long-running pipelines. It detects worker deadlocks via mtime velocity, sweeps expired TTL artifacts (apoptosis), flags rolling Z-score log-rate spikes, and blocks destructive shell/SQL/git commands.

## Architecture
- `src/stigmergy_guard/engine.py` & `models.py`: Typed public API (`detect_stigmergy_deadlocks`, `sweep_apoptosis_ttl`, `detect_luhmann_log_spikes`, `classify_bash_negativa`, `scan_filesystem_apoptosis`, `audit_guard_bundle`).
- `src/stigmergy_guard/rust_core/`: Subprocess stdio JSON worker bridge (`worker.py`) with exact pure-Python fallback (`fallback.py`).
- `rust/src/`: Pure Safe Rust (`#![forbid(unsafe_code)]`) crate `stigmergy_guard_core`.
- `src/stigmergy_guard/cli.py`: 9 subcommands (`deadlocks`, `apoptosis`, `spikes`, `negativa`, `scan-fs`, `audit`, `verify-license`, `benchmark`, `mcp`).
- `src/stigmergy_guard/mcp_server.py`: Stdio JSON-RPC 2.0 MCP server (`protocolVersion: 2026-07-28`).

## Core Mechanics
1. **Stigmergy Deadlock Detection**: Tracks artifact/log mtime velocity against `stall_threshold_sec` to classify workers as `healthy`, `stopped`, or `zombie_deadlock`.
2. **Apoptosis TTL Sweeper**: Identifies expired scratch files, temp tokens, and stale resources from JSON or filesystem trees (`scan-fs`).
3. **Luhmann Rolling Z-Score Spike Detector**: Computes rolling baseline mean/stddev over `window` samples and flags anomalies exceeding `z_threshold`.
4. **Via-Negativa Command Classifier**: Scores blast radius (`0.0..1.0`) and blocks high-risk destructive commands (e.g., recursive root deletes, force pushes, unguarded drops).
