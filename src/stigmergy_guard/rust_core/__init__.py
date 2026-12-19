"""Rust-first dispatch layer with exact pure-Python fallback parity."""

from __future__ import annotations

import time
from collections.abc import Sequence
from typing import Any

from . import fallback
from .worker import call_worker, find_worker_binary


def using_rust_backend() -> bool:
    return find_worker_binary() is not None


def _dispatch(op: str, payload: dict[str, Any], backend: str) -> dict[str, Any] | None:
    if backend == "python":
        return None
    if backend in ("auto", "rust"):
        res = call_worker(op, payload)
        if res is not None:
            return res
        if backend == "rust":
            raise RuntimeError("Rust worker binary 'stigmergy-guard-worker' is unavailable")
        return None
    raise ValueError(f"Unknown backend {backend!r}; expected 'auto', 'rust', or 'python'.")


def ping_raw(*, backend: str = "auto") -> dict[str, Any]:
    res = _dispatch("ping", {}, backend)
    return res if res is not None else fallback.ping()


def detect_stigmergy_deadlocks_raw(
    workers: Sequence[Any],
    *,
    now_ts: float | None = None,
    stall_threshold_sec: float = 60.0,
    backend: str = "auto",
) -> dict[str, Any]:
    norm = [dict(w) if hasattr(w, "items") else w for w in workers]
    payload: dict[str, Any] = {
        "workers": norm,
        "stall_threshold_sec": float(stall_threshold_sec),
    }
    if now_ts is not None:
        payload["now_ts"] = float(now_ts)
    res = _dispatch("detect_stigmergy_deadlocks", payload, backend)
    return (
        res
        if res is not None
        else fallback.detect_stigmergy_deadlocks(
            norm,
            now_ts=now_ts,
            stall_threshold_sec=stall_threshold_sec,
        )
    )


def sweep_apoptosis_ttl_raw(
    resources: Sequence[Any],
    *,
    now_ts: float = 0.0,
    backend: str = "auto",
) -> dict[str, Any]:
    norm = [dict(r) if hasattr(r, "items") else r for r in resources]
    payload: dict[str, Any] = {"resources": norm, "now_ts": float(now_ts)}
    res = _dispatch("sweep_apoptosis_ttl", payload, backend)
    return res if res is not None else fallback.sweep_apoptosis_ttl(norm, now_ts=now_ts)


def detect_luhmann_log_spikes_raw(
    rates: Sequence[Any],
    *,
    window: int = 5,
    z_threshold: float = 2.5,
    backend: str = "auto",
) -> dict[str, Any]:
    norm = list(rates)
    payload: dict[str, Any] = {
        "rates": norm,
        "window": int(window),
        "z_threshold": float(z_threshold),
    }
    res = _dispatch("detect_luhmann_log_spikes", payload, backend)
    return (
        res
        if res is not None
        else fallback.detect_luhmann_log_spikes(norm, window=window, z_threshold=z_threshold)
    )


def classify_bash_negativa_raw(
    command: str,
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    res = _dispatch("classify_bash_negativa", {"command": command}, backend)
    return res if res is not None else fallback.classify_bash_negativa(command)


def benchmark_backends(iterations: int = 200) -> dict[str, Any]:
    iters = max(1, min(int(iterations), 5000))
    workers = [
        {
            "worker_id": "w1",
            "pid_alive": True,
            "last_mtime": 100.0,
            "prev_mtime": 100.0,
            "now_ts": 200.0,
        }
    ]
    resources = [{"resource_id": "flag-1", "created_ts": 100.0, "ttl_seconds": 300.0}]
    rates = [10.0, 11.0, 9.5, 10.5, 10.0, 50.0]
    cmd = "rm -rf /"

    t0 = time.perf_counter()
    for _ in range(iters):
        fallback.detect_stigmergy_deadlocks(workers)
        fallback.sweep_apoptosis_ttl(resources, now_ts=500.0)
        fallback.detect_luhmann_log_spikes(rates)
        fallback.classify_bash_negativa(cmd)
    py_us = ((time.perf_counter() - t0) / iters) * 1_000_000.0

    rust_avail = using_rust_backend()
    rust_us: float | None = None
    if rust_avail:
        r_iters = min(iters, 100)
        t1 = time.perf_counter()
        for _ in range(r_iters):
            detect_stigmergy_deadlocks_raw(workers, backend="rust")
            sweep_apoptosis_ttl_raw(resources, now_ts=500.0, backend="rust")
            detect_luhmann_log_spikes_raw(rates, backend="rust")
            classify_bash_negativa_raw(cmd, backend="rust")
        rust_us = ((time.perf_counter() - t1) / r_iters) * 1_000_000.0

    return {
        "iterations": iters,
        "rust_available": rust_avail,
        "python_us_per_iter": round(py_us, 2),
        "rust_us_per_iter": round(rust_us, 2) if rust_us is not None else None,
        "backend_active": "rust" if rust_avail else "python",
    }
