# Competitive Research: `stigmergy-guard`

## Executive Summary

Autonomous agent swarms fail silently in four recurring ways: **stigmergic coordination deadlocks**, **expired scratch-file bloat**, **runaway token/log spikes**, and **destructive bash commands** (`rm -rf`). Open-source guardrails solve these separately: **`amih/guardrail`** (signature-hashing loop circuit breaker), **`christopherkarani/ryk`** (shell command guardrail + OS Landlock/Seatbelt sandboxing), **`roboticforce/agent-guardrails`** (hard policy blocklists), **`sagarchhatrala/agent-circuit-breaker`** (pre-execution command evaluator), and **`aws-samples/sample-agent-tool-circuit-breaker`**. `stigmergy-guard` unifies **deadlock detection, TTL apoptosis scanning, sliding-window z-score spike detection, and pre-execution bash classification** in one zero-dependency Python + `#![forbid(unsafe_code)]` Rust package with an 8-tool Stdio MCP server.

## Key Research Findings (Cited)

1. **Stigmergic coordination research proves indirect pheromone/state signals prevent deadlocks.** Foundational work in *Computers in Industry* (DOI `10.1016/S0166-3615(03)00123-4`) and recent swarm papers (`arXiv:2109.10761`, `arXiv:2510.03592`) show how local state monitoring and volatility/decay avoid stalled swarms ([doi:10.1016/S0166-3615(03)00123-4](https://doi.org/10.1016/S0166-3615(03)00123-4), [arXiv:2109.10761](https://arxiv.org/abs/2109.10761), [arXiv:2510.03592](https://arxiv.org/abs/2510.03592)).
2. **`amih/guardrail` introduces failure-aware loop circuit breakers.** Uses signature hashing in `breaker.js` to terminate runaway agent loops mid-flight before burning token budgets ([amih/guardrail](https://github.com/amih/guardrail)).
3. **`christopherkarani/ryk` combines bash guardrails with OS-level sandboxing.** Blocks `rm -rf`, `curl | sh`, and unauthorized MCP actions while leveraging **Landlock** (Linux) and **Seatbelt** (macOS) ([christopherkarani/ryk](https://github.com/christopherkarani/ryk)).
4. **`roboticforce/agent-guardrails` and `sagarchhatrala/agent-circuit-breaker` enforce deterministic pre-exec policies.** Block destructive cloud, Kubernetes, Terraform, database, and filesystem commands before shell execution ([roboticforce/agent-guardrails](https://github.com/roboticforce/agent-guardrails), [sagarchhatrala/agent-circuit-breaker](https://github.com/sagarchhatrala/agent-circuit-breaker)).
5. **`aws-samples/sample-agent-tool-circuit-breaker` targets production cloud agent tools.** Uses AWS AppConfig to dynamically disable misbehaving Bedrock agent tools ([aws-samples](https://github.com/aws-samples/sample-agent-tool-circuit-breaker)).
6. **Sliding-window z-score detection + TTL eviction keep runtime monitoring `O(1)`-bounded.** Pairing rolling mean/std anomaly alerts with TTL garbage collection prevents runaway memory and disk bloat from orphaned agent state.

## Competitor Profiles

### 1. `christopherkarani/ryk`
- **Architecture:** Local binary wrapper intercepting shell/MCP commands for coding agents, backed by OS Landlock/Seatbelt sandboxing.
- **Strengths:** Real kernel-level file/network isolation plus `allow`/`ask`/`deny` audit dashboard.
- **Limitations:** Focused on command interception and sandboxing rather than stigmergic deadlock detection, sliding-window z-score spike detection, or scratch TTL apoptosis scanning.

### 2. `amih/guardrail`
- **Architecture:** Fail-closed AI gateway proxy using signature hashing (`breaker.js`) to detect stuck loops.
- **Strengths:** Cuts off repetitive failing LLM/tool loops mid-flight before API bills spike.
- **Limitations:** Proxy-level loop breaker without filesystem TTL scanning, deadlock `last_mtime` checks, or bash command classification.

### 3. `roboticforce/agent-guardrails` & `sagarchhatrala/agent-circuit-breaker`
- **Architecture:** Deterministic pre-execution blocklists and policy evaluators for shell/infra commands.
- **Strengths:** Strong coverage of destructive cloud, Terraform, Kubernetes, and database commands.
- **Limitations:** No stigmergic deadlock detection, TTL apoptosis sweeping, or sliding-window z-score anomaly detection.

### 4. `aws-samples/sample-agent-tool-circuit-breaker`
- **Architecture:** AWS-native reference implementation using AppConfig for runtime tool disabling.
- **Strengths:** Production cloud pattern for Amazon Bedrock agents.
- **Limitations:** Tied to AWS infrastructure rather than a zero-dependency local CLI/MCP utility.

## Competitive Comparison Matrix

| Dimension | `stigmergy-guard` | `ryk` | `amih/guardrail` | `agent-circuit-breaker` | `aws-samples` breaker |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Stigmergy Deadlock Detection** | **Built-in** | No | Loop hash | No | No |
| **TTL Scratch Apoptosis Scan** | **Built-in** | No | No | No | No |
| **Sliding-Window Z-Score Spikes** | **Built-in** | No | No | No | No |
| **Destructive Bash Classifier** | **Built-in (`negativa`)** | **Yes** | No | **Yes** | No |
| **OS Kernel Sandbox (Landlock)** | No | **Yes** | No | No | IAM/Cloud |
| **HTTP/LLM Proxy Loop Breaker** | No | Partial | **Yes** | No | AppConfig |
| **Pure Safe Rust Core** | Yes (`forbid(unsafe_code)`) | Binary | Node.js | Python/JS | AWS |
| **Stdio MCP Server (8 tools)** | **Built-in** | Wrapper | Proxy | No | No |
| **Runtime Dependencies** | `dependencies = []` | Local bin | Node | Minimal | AWS SDK |
| **License** | Apache-2.0 + SLA | Open source | Open source | Open source | Apache-2.0 |

## When Competitors Are Strictly Superior

- **Choose `christopherkarani/ryk` (or containers/Landlock/Seatbelt)** when you need real **kernel-level OS sandboxing** preventing untrusted shell commands from accessing files or network sockets.
- **Choose `amih/guardrail`** when you need a **fail-closed HTTP/LLM gateway proxy** killing identical retrying API calls mid-flight.
- **Choose `roboticforce/agent-guardrails`** for comprehensive policy blocklists across Kubernetes, Terraform, and cloud CLIs.
- **Choose `aws-samples/sample-agent-tool-circuit-breaker`** for managed Amazon Bedrock deployments using AWS AppConfig.

## Verified Primary Sources

1. Multi-agent coordination and control using stigmergy (*Computers in Industry*, 2003): https://doi.org/10.1016/S0166-3615(03)00123-4
2. Stigmergy-based collision-avoidance for swarms (`arXiv:2109.10761`): https://arxiv.org/abs/2109.10761
3. Stigmergic multi-agent coordination (`arXiv:2510.03592`): https://arxiv.org/abs/2510.03592
4. `amih/guardrail`: https://github.com/amih/guardrail
5. `christopherkarani/ryk`: https://github.com/christopherkarani/ryk
6. `roboticforce/agent-guardrails`: https://github.com/roboticforce/agent-guardrails
7. `sagarchhatrala/agent-circuit-breaker`: https://github.com/sagarchhatrala/agent-circuit-breaker
8. `aws-samples/sample-agent-tool-circuit-breaker`: https://github.com/aws-samples/sample-agent-tool-circuit-breaker
9. `modelcontextprotocol/python-sdk` (MCP transport reference): https://github.com/modelcontextprotocol/python-sdk

## Evaluation & Adoption Rubric

| Criterion | Question to Ask Before Adopting `stigmergy-guard` | Target Answer |
| :--- | :--- | :--- |
| **Swarm Hygiene** | Do you need deadlock + TTL scratch + z-score spike checks? | Yes — all unified in `audit_guard_bundle` |
| **Pre-Exec Bash Guard** | Do you want lightweight command risk classification? | Yes — `classify_bash_negativa` |
| **Kernel Isolation** | Do you need OS-level syscall blocking (`seccomp`/Landlock)? | No — pair with `ryk` or containers |
| **Zero-Dep Local Core** | Do you want zero Python deps + Safe Rust parity? | Yes — `dependencies = []` |

## Recommended Defense-in-Depth Stack
1. **OS Isolation:** Run untrusted agent shells inside containers or Landlock/Seatbelt sandboxes (`ryk`).
2. **LLM Request Proxy:** Stop runaway identical API loops with `amih/guardrail`.
3. **Runtime Swarm Hygiene:** Run `stigmergy-guard` (`deadlocks`, `scan-fs`, `spikes`, `negativa`) to catch stalled workers, expired scratch bloat, and numeric surges locally.

## Summary of Differentiators
1. **4-in-1 swarm hygiene:** Deadlock detection, TTL apoptosis, sliding-window z-score spikes, and bash negativa classification.
2. **Pure Safe Rust core:** `#![forbid(unsafe_code)]` stdio worker (`stigmergy_guard_core`) with pure-Python parity.
3. **Zero runtime dependencies:** `dependencies = []`, Python 3.10–3.13, Apache-2.0 + SLA.
4. **Honest security boundaries:** Explicitly notes `negativa` is not an OS syscall filter.
5. **Dual CLI + 8-tool MCP:** `stigmergy-guard` and `stigmergy-guard-mcp` (plus legacy aliases).
6. **Hardened QA:** `pytest -W error`, `hypothesis>=6.100.0`, and Rust unit tests.

## Quick Selection Guide
- **Stigmergy deadlocks + TTL scratch + z-score spikes + bash classifier** -> `stigmergy-guard`
- **OS kernel sandboxing (Landlock/Seatbelt)** -> `ryk` / containers
- **Fail-closed LLM loop proxy** -> `amih/guardrail`
- **Cloud/Terraform/K8s command blocklists** -> `roboticforce/agent-guardrails`

## Open Questions for Ongoing Evaluation
1. Calibrating default z-score thresholds across bursty vs. steady-state agent telemetry streams.
2. Supporting configurable dry-run vs. enforcement modes for `sweep_apoptosis_ttl`.
3. Benchmarking `stigmergy_guard_core` Rust worker vs. pure-Python fallback on large scratch trees.
4. Documenting clean composition recipes alongside `ryk` and `amih/guardrail`.
5. Keeping `dependencies = []` across Python 3.14+.

## Adoption Checklist
- [ ] Run `stigmergy-guard scan-fs ./scratch` to identify stale expired artifacts.
- [ ] Test `stigmergy-guard negativa` on representative shell commands.
- [ ] Optionally build `rust/` (`cargo build --manifest-path rust/Cargo.toml --release`).
- [ ] Register `stigmergy-guard-mcp` in local zero-egress agent configs.
- [ ] Pair with OS-level sandboxing for untrusted command execution.

## Key Operational Takeaways
- Silent agent deadlocks, stale scratch bloat, and token spikes erode swarm reliability long before hard crashes occur.
- Combining `stigmergy-guard` with OS sandboxing (`ryk`) and request-path loop breakers (`amih/guardrail`) delivers complete runtime safety.
- Zero external runtime dependencies keep local adoption fast and reproducible.

## Standards & Ecosystem Alignment
- **Stigmergy Theory:** Grounded in multi-agent coordination literature (`10.1016/S0166-3615(03)00123-4`, `arXiv:2109.10761`, `arXiv:2510.03592`).
- **Sliding-Window Statistics:** Deterministic rolling z-score detection with zero-variance guards.
- **MCP `2026-07-28`:** Native 8-tool Stdio JSON-RPC 2.0 server.
- **Pure Safe Rust:** `#![forbid(unsafe_code)]` worker with exact Python parity.
- **Zero Egress:** Strictly local evaluation with zero telemetry.
- **Dual License:** Apache-2.0 Community Seed + `LICENSE-COMMERCIAL.md`.

## Release & Maintenance Checklist
- Keep `stigmergy_guard_core` and pure-Python fallback parity tests green on every change.
- Verify zero-variance guards in `detect_luhmann_log_spikes` prevent division-by-zero.
- Preserve Apache-2.0 Community Seed and `LICENSE-COMMERCIAL.md` notices.
- Recommend pairing `negativa` with OS-level Landlock/Seatbelt sandboxing (`ryk`).
- Maintain zero external Python runtime dependencies (`dependencies = []`).
