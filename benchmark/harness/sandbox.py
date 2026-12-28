"""bwrap-isolated Python execution for model-generated code (operator-side only)."""
from __future__ import annotations

import os
import signal
import subprocess
import time
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
VENV_PYTHON = str(BASE / "venv" / "bin" / "python")
BWRAP = "/usr/bin/bwrap"


def truncate_output(text: str, limit: int = 16000) -> str:
    if len(text) <= limit:
        return text
    head = limit // 2
    tail = limit - head
    return (
        text[:head]
        + f"\n...[truncated {len(text) - limit} chars]...\n"
        + text[-tail:]
    )


def run_in_sandbox(sandbox: str | os.PathLike, code: str | None = None,
                   script: str | None = None, timeout: float = 60.0) -> dict:
    sandbox = str(Path(sandbox).resolve())
    if not os.path.isdir(sandbox):
        raise FileNotFoundError(sandbox)
    if (code is None) == (script is None):
        raise ValueError("provide exactly one of code or script")
    env = {
        "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
        "HOME": sandbox,
        "TMPDIR": "/tmp",
        "LANG": "C.UTF-8",
        "LC_ALL": "C.UTF-8",
        "PYTHONIOENCODING": "utf-8",
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    cmd = [
        BWRAP,
        "--ro-bind", "/", "/",
        "--dev", "/dev",
        "--proc", "/proc",
        "--tmpfs", "/tmp",
        "--bind", sandbox, sandbox,
        "--unshare-all",
        "--die-with-parent",
        "--clearenv",
    ]
    for k, v in env.items():
        cmd += ["--setenv", k, v]
    cmd += ["--chdir", sandbox, VENV_PYTHON]
    if code is not None:
        cmd += ["-"]
    else:
        cmd += [script]
    started = time.time()
    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE if code is not None else subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        errors="replace",
        start_new_session=True,
    )
    timed_out = False
    try:
        stdout, stderr = proc.communicate(input=code, timeout=timeout)
        rc = proc.returncode
    except subprocess.TimeoutExpired:
        timed_out = True
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        try:
            stdout, stderr = proc.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            stdout, stderr = "", "timeout cleanup failed"
        rc = -9
    elapsed = time.time() - started
    return {
        "exit_code": rc,
        "stdout": stdout or "",
        "stderr": stderr or "",
        "timed_out": timed_out,
        "elapsed_seconds": round(elapsed, 3),
    }
