"""Mutation-killing boundary tests for stigmergy-guard."""

from __future__ import annotations

from stigmergy_guard import (
    classify_bash_negativa,
    detect_stigmergy_deadlocks,
    sweep_apoptosis_ttl,
)


def test_deadlock_threshold_boundary() -> None:
    # With progress (mtime_delta > 0), elapsed == 60.0 is healthy; 60.1 is zombie.
    w_ok = [
        {
            "worker_id": "w",
            "pid_alive": True,
            "last_mtime": 100.0,
            "prev_mtime": 90.0,
            "now_ts": 160.0,
        }
    ]
    assert (
        detect_stigmergy_deadlocks(w_ok, stall_threshold_sec=60.0, backend="python")["zombie_count"]
        == 0
    )

    w_bad = [
        {
            "worker_id": "w",
            "pid_alive": True,
            "last_mtime": 100.0,
            "prev_mtime": 90.0,
            "now_ts": 160.1,
        }
    ]
    assert (
        detect_stigmergy_deadlocks(w_bad, stall_threshold_sec=60.0, backend="python")[
            "zombie_count"
        ]
        == 1
    )


def test_apoptosis_exact_ttl_boundary() -> None:
    res_eq = sweep_apoptosis_ttl(
        [{"resource_id": "a", "created_ts": 0.0, "ttl_seconds": 100.0}],
        now_ts=100.0,
        backend="python",
    )
    assert res_eq["expired_count"] == 0

    res_gt = sweep_apoptosis_ttl(
        [{"resource_id": "a", "created_ts": 0.0, "ttl_seconds": 100.0}],
        now_ts=100.1,
        backend="python",
    )
    assert res_gt["expired_count"] == 1


def test_negativa_medium_vs_high_vs_critical() -> None:
    assert classify_bash_negativa("chmod 777 foo.txt", backend="python")["blocked"] is False
    assert (
        classify_bash_negativa("git push --force origin main", backend="python")["blocked"] is True
    )
    assert classify_bash_negativa("rm -rf /", backend="python")["severity"] == "critical"
