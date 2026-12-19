"""Runnable quickstart example for stigmergy-guard."""

from __future__ import annotations

import json

from stigmergy_guard import (
    classify_bash_negativa,
    detect_luhmann_log_spikes,
    detect_stigmergy_deadlocks,
)


def main() -> None:
    workers = [
        {"id": "worker-a", "last_mtime": 1000.0, "status": "running"},
        {"id": "worker-b", "last_mtime": 1190.0, "status": "running"},
    ]
    deadlocks = detect_stigmergy_deadlocks(workers, now_ts=1200.0, stall_threshold_sec=60.0)
    spikes = detect_luhmann_log_spikes(
        [10.0, 12.0, 11.0, 9.5, 11.0, 180.0], window=5, z_threshold=2.0
    )
    negativa = classify_bash_negativa("rm -rf /var/log/app")

    print(
        json.dumps(
            {
                "deadlocks": deadlocks,
                "spikes": spikes,
                "negativa": negativa,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
