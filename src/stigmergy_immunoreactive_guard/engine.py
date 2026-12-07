"""Core stigmergy-immunoreactive-guard engine."""
from __future__ import annotations

import time
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from .rust_core import (
    classify_bash_negativa_raw,
    detect_luhmann_log_spikes_raw,
    detect_stigmergy_deadlocks_raw,
    sweep_apoptosis_ttl_raw,
)


def detect_stigmergy_deadlocks(
    workers: Sequence[Any],
    *,
    now_ts: float | None = None,
    stall_threshold_sec: float = 60.0,
    backend: str = "auto",
) -> dict[str, Any]:
    """Evaluate worker/daemon health via artifact & log progress-trace mtime velocity."""
    return detect_stigmergy_deadlocks_raw(
        workers,
        now_ts=now_ts,
        stall_threshold_sec=stall_threshold_sec,
        backend=backend,
    )


def sweep_apoptosis_ttl(
    resources: Sequence[Any],
    *,
    now_ts: float = 0.0,
    backend: str = "auto",
) -> dict[str, Any]:
    """Scan for expired feature flags, temp tokens, and stale resources."""
    return sweep_apoptosis_ttl_raw(resources, now_ts=now_ts, backend=backend)


def detect_luhmann_log_spikes(
    rates: Sequence[Any],
    *,
    window: int = 5,
    z_threshold: float = 2.5,
    backend: str = "auto",
) -> dict[str, Any]:
    """Detect rolling Z-score structural log-rate anomalies."""
    return detect_luhmann_log_spikes_raw(
        rates,
        window=window,
        z_threshold=z_threshold,
        backend=backend,
    )


def classify_bash_negativa(
    command: str,
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    """Intercept destructive bash/SQL/git commands and score blast radius."""
    return classify_bash_negativa_raw(command, backend=backend)


def scan_filesystem_apoptosis(
    root: Path,
    *,
    ttl_seconds: float = 86400.0,
    now_ts: float | None = None,
    backend: str = "auto",
) -> dict[str, Any]:
    """Scan a directory tree for stale files exceeding TTL using apoptosis sweeper."""
    eff_now = float(now_ts) if now_ts is not None else time.time()
    resources: list[dict[str, Any]] = []
    if root.is_dir():
        for p in sorted(root.rglob("*")):
            if p.is_file():
                st = p.stat()
                resources.append(
                    {
                        "resource_id": str(p.relative_to(root)),
                        "kind": "file",
                        "created_ts": st.st_mtime,
                        "ttl_seconds": ttl_seconds,
                        "pinned": False,
                    }
                )
    return sweep_apoptosis_ttl(resources, now_ts=eff_now, backend=backend)


def audit_guard_bundle(bundle: Mapping[str, Any], *, backend: str = "auto") -> dict[str, Any]:
    """Run all 4 immunoreactive guard checks over a composite telemetry bundle."""
    deadlocks = detect_stigmergy_deadlocks(
        bundle.get("workers", []),
        now_ts=bundle.get("now_ts"),
        stall_threshold_sec=float(bundle.get("stall_threshold_sec", 60.0)),
        backend=backend,
    )
    apoptosis = sweep_apoptosis_ttl(
        bundle.get("resources", []),
        now_ts=float(bundle.get("now_ts", 0.0)),
        backend=backend,
    )
    spikes = detect_luhmann_log_spikes(
        bundle.get("rates", []),
        window=int(bundle.get("window", 5)),
        z_threshold=float(bundle.get("z_threshold", 2.5)),
        backend=backend,
    )
    negativa = classify_bash_negativa(
        str(bundle.get("command", "echo ok")),
        backend=backend,
    )

    healthy = (
        deadlocks["zombie_count"] == 0
        and apoptosis["expired_count"] == 0
        and spikes["spike_count"] == 0
        and negativa["blocked"] is False
    )
    return {
        "overall_healthy": healthy,
        "deadlocks": deadlocks,
        "apoptosis": apoptosis,
        "spikes": spikes,
        "negativa": negativa,
    }
