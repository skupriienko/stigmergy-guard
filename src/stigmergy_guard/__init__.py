"""Zero-dependency stigmergy immunoreactive guard with Pure Safe Rust core."""

from __future__ import annotations

from .engine import (
    audit_guard_bundle,
    classify_bash_negativa,
    detect_luhmann_log_spikes,
    detect_stigmergy_deadlocks,
    scan_filesystem_apoptosis,
    sweep_apoptosis_ttl,
)
from .license_guard import issue_offline_token, verify_license_token
from .rust_core import benchmark_backends, using_rust_backend

__version__ = "1.0.2"

__all__ = [
    "__version__",
    "audit_guard_bundle",
    "benchmark_backends",
    "classify_bash_negativa",
    "detect_luhmann_log_spikes",
    "detect_stigmergy_deadlocks",
    "issue_offline_token",
    "scan_filesystem_apoptosis",
    "sweep_apoptosis_ttl",
    "using_rust_backend",
    "verify_license_token",
]
