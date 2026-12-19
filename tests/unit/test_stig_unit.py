"""Unit tests for stigmergy-guard."""

from __future__ import annotations

from pathlib import Path

from stigmergy_guard import (
    audit_guard_bundle,
    classify_bash_negativa,
    detect_luhmann_log_spikes,
    detect_stigmergy_deadlocks,
    issue_offline_token,
    scan_filesystem_apoptosis,
    sweep_apoptosis_ttl,
    verify_license_token,
)


def test_detect_stigmergy_deadlocks_catches_zombie() -> None:
    workers = [
        {
            "worker_id": "w1",
            "pid_alive": True,
            "last_mtime": 100.0,
            "prev_mtime": 100.0,
            "now_ts": 200.0,
        },
        {
            "worker_id": "w2",
            "pid_alive": True,
            "last_mtime": 195.0,
            "prev_mtime": 180.0,
            "now_ts": 200.0,
        },
    ]
    res = detect_stigmergy_deadlocks(workers, stall_threshold_sec=60.0, backend="python")
    assert res["status"] == "deadlock_detected"
    assert res["zombie_count"] == 1
    assert res["zombie_workers"] == ["w1"]
    assert res["healthy_count"] == 1


def test_sweep_apoptosis_ttl_respects_pinned() -> None:
    resources = [
        {"resource_id": "flag-old", "created_ts": 100.0, "ttl_seconds": 300.0, "pinned": False},
        {"resource_id": "flag-pin", "created_ts": 100.0, "ttl_seconds": 300.0, "pinned": True},
        {"resource_id": "flag-new", "created_ts": 450.0, "ttl_seconds": 300.0, "pinned": False},
    ]
    res = sweep_apoptosis_ttl(resources, now_ts=500.0, backend="python")
    assert res["status"] == "sweep_required"
    assert res["expired_count"] == 1
    assert res["expired_ids"] == ["flag-old"]
    assert res["pinned_count"] == 1


def test_detect_luhmann_log_spikes_identifies_anomaly() -> None:
    rates = [10.0, 11.0, 9.5, 10.5, 10.0, 50.0]
    res = detect_luhmann_log_spikes(rates, window=5, z_threshold=2.5, backend="python")
    assert res["status"] == "anomaly"
    assert res["spike_count"] == 1
    assert res["spikes"][0]["index"] == 5


def test_classify_bash_negativa_and_license() -> None:
    crit = classify_bash_negativa("rm -rf /", backend="python")
    assert crit["blocked"] is True
    assert crit["severity"] == "critical"

    safe = classify_bash_negativa("pytest -q", backend="python")
    assert safe["blocked"] is False
    assert safe["severity"] == "low"

    tok = issue_offline_token("acme", "team")
    ver = verify_license_token(tok)
    assert ver["valid"] is True
    assert ver["org"] == "acme"


def test_scan_fs_and_audit_bundle(tmp_path: Path) -> None:
    f = tmp_path / "stale.tmp"
    f.write_text("temp", encoding="utf-8")
    fs_res = scan_filesystem_apoptosis(tmp_path, ttl_seconds=0.0, now_ts=1e12, backend="python")
    assert fs_res["expired_count"] == 1

    bundle = {
        "now_ts": 200.0,
        "workers": [
            {"worker_id": "w1", "pid_alive": True, "last_mtime": 195.0, "prev_mtime": 190.0}
        ],
        "resources": [{"resource_id": "r1", "created_ts": 190.0, "ttl_seconds": 60.0}],
        "rates": [10.0, 10.0, 10.0],
        "command": "ls -la",
    }
    aud = audit_guard_bundle(bundle, backend="python")
    assert aud["overall_healthy"] is True
