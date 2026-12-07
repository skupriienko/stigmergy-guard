"""Fuzz and adversarial input resilience tests."""
from __future__ import annotations

import io
import json

from stigmergy_immunoreactive_guard.mcp_server import MAX_STDIN_LINE_BYTES, run_stdio_server
from stigmergy_immunoreactive_guard.rust_core.fallback import (
    classify_bash_negativa,
    detect_luhmann_log_spikes,
    detect_stigmergy_deadlocks,
    sweep_apoptosis_ttl,
)


def test_fuzz_empty_inputs() -> None:
    assert detect_stigmergy_deadlocks([])["status"] == "healthy"
    assert sweep_apoptosis_ttl([])["status"] == "clean"
    assert detect_luhmann_log_spikes([])["status"] == "nominal"
    assert classify_bash_negativa("")["blocked"] is False


def test_mcp_4mib_guard_and_malformed_json() -> None:
    oversized = "x" * (MAX_STDIN_LINE_BYTES + 16) + "\n"
    bad_json = "{not-valid-json\n"
    stdin = io.StringIO(oversized + bad_json)
    stdout = io.StringIO()
    run_stdio_server(stdin=stdin, stdout=stdout)
    lines = [json.loads(line) for line in stdout.getvalue().splitlines() if line.strip()]
    assert len(lines) == 2
    assert lines[0]["error"]["code"] == -32600
    assert lines[1]["error"]["code"] == -32700
