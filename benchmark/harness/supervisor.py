#!/usr/bin/env python3
"""Supervisor: keeps daemon.py alive until all runs are finished. Does not restart onw."""
from __future__ import annotations

import fcntl
import json
import subprocess
import sys
import time
from pathlib import Path

HARNESS_DIR = Path(__file__).resolve().parent
BASE_DIR = HARNESS_DIR.parent
PYTHON = str(BASE_DIR / "venv" / "bin" / "python")
RUNS_DIR = BASE_DIR / "runs"


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    runs_dir = RUNS_DIR
    if "--runs-dir" in argv:
        runs_dir = Path(argv[argv.index("--runs-dir") + 1])
    runs_dir.mkdir(parents=True, exist_ok=True)
    lock_fh = open(runs_dir / "supervisor.lock", "w", encoding="utf-8")
    try:
        fcntl.flock(lock_fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("another supervisor is already running", file=sys.stderr)
        return 3
    log_path = runs_dir / "supervisor.log"
    restarts = 0
    while True:
        state_path = runs_dir / "state.json"
        if state_path.exists():
            try:
                st = json.loads(state_path.read_text(encoding="utf-8"))
                if st.get("status") == "all_done":
                    return 0
            except Exception:  # noqa: BLE001
                pass
        restarts += 1
        with open(log_path, "a", encoding="utf-8") as log:
            log.write(f"\n=== {time.strftime('%Y-%m-%d %H:%M:%S')} launch #{restarts} ===\n")
            log.flush()
            proc = subprocess.run(
                [PYTHON, str(HARNESS_DIR / "daemon.py"), *argv],
                stdout=log,
                stderr=log,
            )
        if proc.returncode == 0:
            return 0
        with open(log_path, "a", encoding="utf-8") as log:
            log.write(f"daemon exited with code {proc.returncode}; sleeping 15s before restart\n")
        time.sleep(15)
        if restarts >= 200:
            with open(log_path, "a", encoding="utf-8") as log:
                log.write("too many restarts; giving up\n")
            return 2


if __name__ == "__main__":
    raise SystemExit(main())
