"""Pure-Python fallback algorithms with exact parity to stigmergy-guard-worker."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any

_CRITICAL_PATTERNS: tuple[tuple[str, str], ...] = (
    ("rm -rf /", "root_recursive_delete"),
    ("rm -rf /*", "root_wildcard_delete"),
    ("mkfs.", "filesystem_format"),
    ("dd if=", "raw_block_device_write"),
    (":(){:|:&};:", "fork_bomb"),
    ("> /dev/sd", "raw_disk_overwrite"),
    ("chmod -r 777 /", "root_permission_wipe"),
)

_HIGH_PATTERNS: tuple[tuple[str, str], ...] = (
    ("rm -rf", "recursive_force_delete"),
    ("git push --force", "git_force_push"),
    ("git push -f", "git_force_push"),
    ("git reset --hard", "git_hard_reset"),
    ("drop table", "sql_drop_table"),
    ("drop database", "sql_drop_database"),
    ("truncate table", "sql_truncate_table"),
    ("kill -9 -1", "kill_all_processes"),
)

_MEDIUM_PATTERNS: tuple[tuple[str, str], ...] = (
    ("rm -r", "recursive_delete"),
    ("git clean -fd", "git_clean_untracked"),
    ("chmod 777", "world_writable_chmod"),
    ("pkill -9", "force_process_kill"),
    ("docker system prune -a", "docker_prune_all"),
)


def _round4(v: float) -> float:
    return round(v, 4)


def ping() -> dict[str, Any]:
    return {"worker": "python-fallback", "version": "1.0.0", "forbid_unsafe": True}


def detect_stigmergy_deadlocks(
    workers: Sequence[Any],
    *,
    now_ts: float | None = None,
    stall_threshold_sec: float = 60.0,
) -> dict[str, Any]:
    global_thresh = max(1.0, float(stall_threshold_sec))
    zombie_workers: list[str] = []
    results: list[dict[str, Any]] = []
    healthy_count = 0
    stopped_count = 0
    zombie_count = 0

    for idx, item in enumerate(workers):
        if not isinstance(item, Mapping):
            raise TypeError(f"Worker at index {idx} must be a mapping")
        wid = str(item.get("worker_id", "")).strip() or f"worker-{idx}"
        pid_alive = bool(item.get("pid_alive", True))
        last_mtime = float(item.get("last_mtime", 0.0))
        prev_mtime = float(item.get("prev_mtime", last_mtime))
        item_now = item.get("now_ts")
        eff_now = (
            float(item_now)
            if item_now is not None
            else (float(now_ts) if now_ts is not None else last_mtime)
        )
        thresh = max(1.0, float(item.get("stall_threshold_sec", global_thresh)))
        bytes_delta = float(item.get("bytes_written_delta", 0.0))

        elapsed = max(0.0, eff_now - last_mtime)
        mtime_delta = last_mtime - prev_mtime
        no_progress = mtime_delta <= 0.0 and bytes_delta <= 0.0

        if pid_alive and (elapsed > thresh or (no_progress and elapsed > thresh * 0.5)):
            zombie_count += 1
            zombie_workers.append(wid)
            state = "zombie_deadlock"
        elif not pid_alive and elapsed > thresh:
            stopped_count += 1
            state = "stopped"
        else:
            healthy_count += 1
            state = "healthy"

        if bytes_delta > 0.0:
            velocity = _round4(bytes_delta / max(1.0, elapsed))
        elif mtime_delta > 0.0:
            velocity = _round4(1.0 / max(1.0, elapsed))
        else:
            velocity = 0.0

        results.append(
            {
                "worker_id": wid,
                "state": state,
                "elapsed_sec": _round4(elapsed),
                "velocity": velocity,
            }
        )

    status = "deadlock_detected" if zombie_count > 0 else "healthy"
    return {
        "total_workers": len(workers),
        "zombie_count": zombie_count,
        "healthy_count": healthy_count,
        "stopped_count": stopped_count,
        "zombie_workers": zombie_workers,
        "results": results,
        "status": status,
    }


def sweep_apoptosis_ttl(
    resources: Sequence[Any],
    *,
    now_ts: float = 0.0,
) -> dict[str, Any]:
    eff_now = float(now_ts)
    expired_ids: list[str] = []
    active_count = 0
    pinned_count = 0

    for idx, item in enumerate(resources):
        if not isinstance(item, Mapping):
            raise TypeError(f"Resource at index {idx} must be a mapping")
        rid = str(item.get("resource_id", "")).strip() or f"res-{idx}"
        created_ts = float(item.get("created_ts", 0.0))
        ttl = float(item.get("ttl_seconds", 0.0))
        pinned = bool(item.get("pinned", False))

        if pinned:
            pinned_count += 1
        age = max(0.0, eff_now - created_ts)
        is_expired = (not pinned) and ttl >= 0.0 and age > ttl
        if is_expired:
            expired_ids.append(rid)
        else:
            active_count += 1

    total = len(resources)
    expired_count = len(expired_ids)
    ratio = _round4(expired_count / total) if total > 0 else 0.0
    status = "sweep_required" if expired_count > 0 else "clean"

    return {
        "total_resources": total,
        "expired_count": expired_count,
        "active_count": active_count,
        "pinned_count": pinned_count,
        "expired_ids": expired_ids,
        "apoptose_ratio": ratio,
        "status": status,
    }


def detect_luhmann_log_spikes(
    rates: Sequence[Any],
    *,
    window: int = 5,
    z_threshold: float = 2.5,
) -> dict[str, Any]:
    win = max(1, int(window))
    z_thresh = max(0.1, float(z_threshold))
    nums: list[float] = []
    for idx, r in enumerate(rates):
        if not isinstance(r, (int, float)) or isinstance(r, bool):
            raise TypeError(f"Rate at index {idx} must be a number")
        nums.append(float(r))

    spikes: list[dict[str, Any]] = []
    max_z = 0.0

    for i in range(1, len(nums)):
        start = max(0, i - win)
        sl = nums[start:i]
        n = len(sl)
        mean = sum(sl) / n
        var = sum((x - mean) ** 2 for x in sl) / n
        std = math.sqrt(var)
        if std > 1e-9:
            z = (nums[i] - mean) / std
        elif nums[i] > mean * 2.0 and nums[i] > 0.0:
            z = 10.0
        else:
            z = 0.0
        max_z = max(max_z, z)
        if z >= z_thresh:
            spikes.append(
                {
                    "index": i,
                    "rate": _round4(nums[i]),
                    "z_score": _round4(z),
                    "baseline_mean": _round4(mean),
                }
            )

    spike_count = len(spikes)
    status = "anomaly" if spike_count > 0 else "nominal"
    return {
        "sample_count": len(nums),
        "spike_count": spike_count,
        "spikes": spikes,
        "max_z_score": _round4(max_z),
        "status": status,
    }


def classify_bash_negativa(command: str) -> dict[str, Any]:
    if not isinstance(command, str):
        raise TypeError("command must be a string")
    lower = command.lower()
    matched: list[str] = []
    severity = "low"
    score = 0.0
    blocked = False

    for pat, rule in _CRITICAL_PATTERNS:
        if pat in lower:
            matched.append(rule)
            severity = "critical"
            score = 1.0
            blocked = True

    if severity != "critical":
        for pat, rule in _HIGH_PATTERNS:
            if pat in lower:
                matched.append(rule)
                severity = "high"
                score = 0.8
                blocked = True

    if severity == "low":
        for pat, rule in _MEDIUM_PATTERNS:
            if pat in lower:
                matched.append(rule)
                severity = "medium"
                score = 0.45

    if blocked:
        recommendation = "Block execution and require explicit dry-run or scoped target."
    elif severity == "medium":
        recommendation = "Proceed with caution and verify target paths before execution."
    else:
        recommendation = "Command passes Via-Negativa safety gate."

    return {
        "command": command,
        "blocked": blocked,
        "severity": severity,
        "blast_radius_score": score,
        "matched_rules": matched,
        "recommendation": recommendation,
    }
