"""Property-based tests (Hypothesis) for invariants and Rust/Python parity."""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from stigmergy_guard import (
    classify_bash_negativa,
    detect_luhmann_log_spikes,
    detect_stigmergy_deadlocks,
    sweep_apoptosis_ttl,
    using_rust_backend,
)


@given(
    n_workers=st.integers(min_value=0, max_value=8),
    elapsed=st.floats(min_value=0.0, max_value=200.0, allow_nan=False, allow_infinity=False),
)
@settings(max_examples=25)
def test_deadlock_invariants_and_parity(n_workers: int, elapsed: float) -> None:
    workers = [
        {
            "worker_id": f"w{i}",
            "pid_alive": True,
            "last_mtime": 100.0,
            "prev_mtime": 100.0,
            "now_ts": 100.0 + elapsed,
        }
        for i in range(n_workers)
    ]
    py_res = detect_stigmergy_deadlocks(workers, stall_threshold_sec=60.0, backend="python")
    assert py_res["zombie_count"] + py_res["healthy_count"] + py_res["stopped_count"] == n_workers
    if using_rust_backend():
        assert (
            detect_stigmergy_deadlocks(workers, stall_threshold_sec=60.0, backend="rust") == py_res
        )


@given(
    age=st.floats(min_value=0.0, max_value=500.0, allow_nan=False, allow_infinity=False),
    pinned=st.booleans(),
)
@settings(max_examples=25)
def test_apoptosis_invariants_and_parity(age: float, pinned: bool) -> None:
    resources = [{"resource_id": "r1", "created_ts": 0.0, "ttl_seconds": 100.0, "pinned": pinned}]
    py_res = sweep_apoptosis_ttl(resources, now_ts=age, backend="python")
    assert py_res["expired_count"] + py_res["active_count"] == 1
    if pinned:
        assert py_res["expired_count"] == 0
    if using_rust_backend():
        assert sweep_apoptosis_ttl(resources, now_ts=age, backend="rust") == py_res


@given(
    rates=st.lists(
        st.floats(min_value=0.0, max_value=1000.0, allow_nan=False, allow_infinity=False),
        min_size=0,
        max_size=12,
    ),
    cmd=st.text(
        alphabet=st.characters(min_codepoint=32, max_codepoint=126), min_size=0, max_size=60
    ),
)
@settings(max_examples=25)
def test_spikes_and_negativa_parity(rates: list[float], cmd: str) -> None:
    py_sp = detect_luhmann_log_spikes(rates, backend="python")
    py_neg = classify_bash_negativa(cmd, backend="python")
    if using_rust_backend():
        assert detect_luhmann_log_spikes(rates, backend="rust") == py_sp
        assert classify_bash_negativa(cmd, backend="rust") == py_neg
