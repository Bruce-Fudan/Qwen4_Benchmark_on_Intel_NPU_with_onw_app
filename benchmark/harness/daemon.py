#!/usr/bin/env python3
"""Unattended sequential runner for the Qwen4 evaluation.

- Only uses model + messages + stream:true (no sampling/numeric API parameters).
- Streams responses, records raw chunks, and enforces generous client-side watchdogs.
- Never grades: hidden tests are not run; no scoring is computed.
- Persists state atomically; waits for the server if it disappears; retries bounded attempts.
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
import re
import shutil
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

import requests

HARNESS_DIR = Path(__file__).resolve().parent
BASE_DIR = HARNESS_DIR.parent
PROBLEMS_DIR = BASE_DIR / "problems"
DEFAULT_SPECS = HARNESS_DIR / "run_specs.json"
DEFAULT_RUNS = BASE_DIR / "runs"

sys.path.insert(0, str(HARNESS_DIR))
from safety import check_code  # noqa: E402
from sandbox import run_in_sandbox, truncate_output  # noqa: E402
from smoke_tests import SMOKE_TESTS  # noqa: E402

DEFAULT_BASE_URL = "http://127.0.0.1:8000/v1"
DEFAULT_MODEL_ID = "Qwen4-35B-A3B-nf4-onw"

# Generous defaults for slow NPU prefill; all are harness-side, not sent to the API.
DEFAULT_CONFIG = {
    "connect_timeout": 30,
    "socket_read_timeout": 1800,      # 30 min wait for first/next chunk
    "total_response_timeout": 7200,   # 2 h per single assistant response
    "max_output_chars": 200000,       # per single assistant response (reasoning + content)
    "max_context_chars": 240000,      # before sending a request
    "feedback_limit": 16000,          # chars of tool output fed back
    "code_timeout": 60,               # seconds per code execution
    "max_attempts": 3,                # run-level retries for server/watchdog issues
    "max_math_tool_turns": 20,
    "max_coding_submissions": 16,
    "max_agent_actions": 30,
    "max_no_code_reminders": 2,
    "health_interval": 20,            # seconds between health checks while waiting
    "cooldown_after_abort": 45,       # seconds to let server settle after stream abort
    "repeat_chunk_limit": 200,        # identical consecutive text chunks to flag loop
}

ALL_DONE_STATUSES = {
    "completed", "turn_limit", "watchdog_abort", "context_limit",
    "dangerous_code", "server_unavailable", "api_error", "harness_error",
    "interrupted",
}


class ServerProblem(Exception):
    pass


class ApiError(Exception):
    def __init__(self, status: int, body: str):
        super().__init__(f"HTTP {status}: {body[:500]}")
        self.status = status
        self.body = body


class WatchdogAbort(Exception):
    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


class DangerousCode(Exception):
    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


class ContextLimit(Exception):
    pass


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def atomic_write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=2)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def append_event(events_path: Path, event: dict) -> None:
    event = {"time": now_iso(), **event}
    events_path.parent.mkdir(parents=True, exist_ok=True)
    with open(events_path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(event, ensure_ascii=False) + "\n")
        fh.flush()
        os.fsync(fh.fileno())


def save_messages(path: Path, messages: list[dict]) -> None:
    atomic_write_json(path, messages)


def messages_chars(messages: list[dict]) -> int:
    return sum(len(str(m.get("content", ""))) for m in messages)


def extract_python_blocks(text: str) -> list[str]:
    blocks = []
    for m in re.finditer(r"```(?:python|py)?[ \t]*\r?\n?(.*?)```", text, flags=re.S | re.I):
        blocks.append(m.group(1))
    return blocks


def has_final_marker(text: str) -> bool:
    return re.search(r"(?m)^\s*FINAL\b", text) is not None


def check_health(base_url: str, model_id: str) -> tuple[bool, str]:
    try:
        root = base_url.rstrip("/")
        if root.endswith("/v1"):
            root = root[:-3]
        # /health is a cheap liveness probe; fall back to /v1/models if /health is absent.
        try:
            hr = requests.get(root + "/health", timeout=(5, 10))
            if hr.status_code == 200:
                hj = hr.json()
                if isinstance(hj, dict) and hj.get("status") not in (None, "ok"):
                    return False, f"health status={hj.get('status')}"
                if isinstance(hj, dict) and hj.get("model") not in (None, model_id):
                    return False, f"health model={hj.get('model')}"
        except Exception:  # noqa: BLE001
            pass
        r = requests.get(base_url.rstrip("/") + "/models", timeout=(5, 10))
        if r.status_code != 200:
            return False, f"HTTP {r.status_code}"
        data = r.json()
        ids = [m.get("id") for m in data.get("data", []) if isinstance(m, dict)]
        if model_id not in ids:
            return False, f"model {model_id} not listed; ids={ids}"
        return True, "ok"
    except Exception as exc:  # noqa: BLE001
        return False, f"{type(exc).__name__}: {exc}"


def wait_for_health(base_url: str, model_id: str, events_path: Path, run_id: str | None,
                    cfg: dict) -> None:
    append_event(events_path, {"event": "server_wait_start", "run_id": run_id})
    while True:
        ok, msg = check_health(base_url, model_id)
        if ok:
            append_event(events_path, {"event": "server_ready", "run_id": run_id})
            return
        append_event(events_path, {"event": "server_still_down", "run_id": run_id, "reason": msg})
        time.sleep(cfg["health_interval"])


def _content_to_str(value) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        parts = []
        for item in value:
            if isinstance(item, dict) and isinstance(item.get("text"), str):
                parts.append(item["text"])
            elif isinstance(item, str):
                parts.append(item)
        return "".join(parts)
    return str(value)


def stream_chat(base_url: str, model_id: str, messages: list[dict], turn_dir: Path,
                turn_no: int, cfg: dict, events_path: Path, run_id: str) -> dict:
    payload = {"model": model_id, "messages": messages, "stream": True}
    atomic_write_json(turn_dir / f"request_{turn_no:02d}.json", payload)
    stream_path = turn_dir / f"stream_{turn_no:02d}.jsonl"
    content_parts: list[str] = []
    reasoning_parts: list[str] = []
    chunks = 0
    finish_reason = None
    usage = None
    started = time.time()
    last_chunk_text = None
    same_chunk_count = 0
    abort_reason = None
    read_error = None
    done_seen = False
    resp = None
    try:
        try:
            resp = requests.post(
                base_url.rstrip("/") + "/chat/completions",
                json=payload,
                stream=True,
                timeout=(cfg["connect_timeout"], cfg["socket_read_timeout"]),
            )
        except requests.RequestException as exc:
            raise ServerProblem(f"request failed: {type(exc).__name__}: {exc}") from exc
        if resp.status_code != 200:
            body = ""
            try:
                body = resp.text
            except Exception:  # noqa: BLE001
                pass
            if resp.status_code == 429 or resp.status_code >= 500:
                raise ServerProblem(f"HTTP {resp.status_code}: {body[:2000]}")
            raise ApiError(resp.status_code, body[:8000])
        with open(stream_path, "a", encoding="utf-8") as sf:
            try:
                iterator = resp.iter_lines(decode_unicode=True)
                for raw_line in iterator:
                    elapsed = time.time() - started
                    if elapsed > cfg["total_response_timeout"]:
                        abort_reason = f"total_timeout ({elapsed:.0f}s > {cfg['total_response_timeout']}s)"
                        break
                    if raw_line is None:
                        continue
                    if isinstance(raw_line, bytes):
                        raw_line = raw_line.decode("utf-8", "replace")
                    line = raw_line.strip()
                    if not line:
                        continue
                    if not line.startswith("data:"):
                        # ignore SSE event/comment lines but record them
                        sf.write(json.dumps({"t": time.time(), "non_data": line}, ensure_ascii=False) + "\n")
                        sf.flush()
                        continue
                    data_str = line[5:].strip()
                    if data_str == "[DONE]":
                        done_seen = True
                        break
                    try:
                        obj = json.loads(data_str)
                    except json.JSONDecodeError:
                        sf.write(json.dumps({"t": time.time(), "raw": data_str}, ensure_ascii=False) + "\n")
                        sf.flush()
                        continue
                    sf.write(json.dumps({"t": time.time(), "obj": obj}, ensure_ascii=False) + "\n")
                    sf.flush()
                    if isinstance(obj, dict) and obj.get("usage"):
                        usage = obj["usage"]
                    choices = obj.get("choices") if isinstance(obj, dict) else None
                    chunk_content = ""
                    chunk_reasoning = ""
                    if isinstance(choices, list):
                        for ch in choices:
                            if not isinstance(ch, dict):
                                continue
                            if ch.get("finish_reason") is not None:
                                finish_reason = ch.get("finish_reason")
                            delta = ch.get("delta")
                            if delta is None:
                                delta = ch.get("message") or {}
                            if isinstance(delta, dict):
                                chunk_content += _content_to_str(delta.get("content"))
                                rv = delta.get("reasoning_content")
                                if rv is None:
                                    rv = delta.get("reasoning")
                                chunk_reasoning += _content_to_str(rv)
                            if not chunk_content and not chunk_reasoning and isinstance(ch.get("text"), str):
                                chunk_content += ch["text"]
                    if chunk_content:
                        content_parts.append(chunk_content)
                    if chunk_reasoning:
                        reasoning_parts.append(chunk_reasoning)
                    chunks += 1
                    joined_chunk = chunk_content + chunk_reasoning
                    if joined_chunk and joined_chunk == last_chunk_text:
                        same_chunk_count += 1
                    else:
                        last_chunk_text = joined_chunk if joined_chunk else None
                        same_chunk_count = 1
                    total_chars = sum(map(len, content_parts)) + sum(map(len, reasoning_parts))
                    if total_chars > cfg["max_output_chars"]:
                        abort_reason = f"max_output_chars ({total_chars} > {cfg['max_output_chars']})"
                        break
                    if same_chunk_count >= cfg["repeat_chunk_limit"] and len(joined_chunk) >= 8:
                        abort_reason = f"repeated_chunk_loop ({same_chunk_count} identical chunks)"
                        break
            except requests.RequestException as exc:
                read_error = f"{type(exc).__name__}: {exc}"
    finally:
        if resp is not None:
            try:
                resp.close()
            except Exception:  # noqa: BLE001
                pass

    elapsed = time.time() - started
    content = "".join(content_parts)
    reasoning = "".join(reasoning_parts)
    if abort_reason is None and read_error is None and not done_seen and finish_reason is None:
        read_error = "stream ended without finish_reason or [DONE] (possible server disconnect/OOM)"
    meta = {
        "run_id": run_id,
        "turn": turn_no,
        "started_at": now_iso(),
        "elapsed_seconds": round(elapsed, 3),
        "chunks": chunks,
        "content_chars": len(content),
        "reasoning_chars": len(reasoning),
        "finish_reason": finish_reason,
        "usage": usage,
        "done_seen": done_seen,
        "abort_reason": abort_reason,
        "read_error": read_error,
        "complete": abort_reason is None and read_error is None,
    }
    atomic_write_json(turn_dir / f"response_{turn_no:02d}.json", {
        "meta": meta, "content": content, "reasoning": reasoning,
    })
    (turn_dir / f"content_{turn_no:02d}.txt").write_text(content, encoding="utf-8")
    (turn_dir / f"reasoning_{turn_no:02d}.txt").write_text(reasoning, encoding="utf-8")
    append_event(events_path, {
        "event": "model_response", "run_id": run_id, "turn": turn_no,
        "elapsed_seconds": meta["elapsed_seconds"], "content_chars": len(content),
        "reasoning_chars": len(reasoning), "finish_reason": finish_reason,
        "abort_reason": abort_reason, "read_error": read_error,
    })
    if abort_reason:
        raise WatchdogAbort(abort_reason)
    if read_error:
        raise ServerProblem(f"stream read error: {read_error}")
    if not content and not reasoning:
        raise ServerProblem("empty response (no content/reasoning)")
    return {"content": content, "reasoning": reasoning, "meta": meta}


def format_feedback(result: dict, limit: int) -> str:
    stdout = truncate_output(result.get("stdout", ""), limit)
    stderr = truncate_output(result.get("stderr", ""), limit)
    parts = [f"exit_code: {result.get('exit_code')}"]
    if result.get("timed_out"):
        parts.append("timed_out: true")
    parts.append(f"elapsed_seconds: {result.get('elapsed_seconds')}")
    parts.append("stdout:\n" + stdout)
    parts.append("stderr:\n" + stderr)
    return "\n".join(parts)


def copy_workspace(qid: str, dest: Path) -> None:
    src = PROBLEMS_DIR / "agent" / qid / "workspace"
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest)


def run_attempt(spec: dict, attempt_dir: Path, cfg: dict, base_url: str, model_id: str,
                events_path: Path, run_id: str) -> str:
    """Run one attempt of one run. Returns normal terminal status (completed/turn_limit/etc.)."""
    qid = spec["qid"]
    category = spec["category"]
    setting = spec["setting"]
    attempt_dir.mkdir(parents=True, exist_ok=True)
    sandbox = attempt_dir / "sandbox"
    sandbox.mkdir(parents=True, exist_ok=True)
    tool_dir = attempt_dir / "tool_calls"
    tool_dir.mkdir(exist_ok=True)
    messages_path = attempt_dir / "messages.json"

    if category == "agent":
        copy_workspace(qid, sandbox)

    messages = [
        {"role": "system", "content": spec["system"]},
        {"role": "user", "content": spec["user"]},
    ]
    save_messages(messages_path, messages)

    api_calls = 0
    code_turns = 0
    no_code_reminders = 0
    latest_solution = None
    latest_solution_syntax_ok = None
    attempt_started = time.time()

    def log_attempt_meta(status: str, error: str = "", extra: dict | None = None):
        meta = {
            "run_id": run_id,
            "qid": qid,
            "category": category,
            "setting": setting,
            "status": status,
            "error": error,
            "api_calls": api_calls,
            "code_turns": code_turns,
            "latest_solution_syntax_ok": latest_solution_syntax_ok,
            "elapsed_seconds": round(time.time() - attempt_started, 3),
            "finished_at": now_iso(),
        }
        if extra:
            meta.update(extra)
        atomic_write_json(attempt_dir / "meta.json", meta)

    try:
        while True:
            if messages_chars(messages) > cfg["max_context_chars"]:
                raise ContextLimit(
                    f"messages_chars {messages_chars(messages)} > {cfg['max_context_chars']}"
                )
            ok, msg = check_health(base_url, model_id)
            if not ok:
                raise ServerProblem(f"health check failed: {msg}")
            api_calls += 1
            turn_dir = attempt_dir / "api"
            turn_dir.mkdir(exist_ok=True)
            resp = stream_chat(base_url, model_id, messages, turn_dir, api_calls, cfg, events_path, run_id)
            content = resp["content"]
            reasoning = resp["reasoning"]
            visible = content if content.strip() else reasoning
            messages.append({"role": "assistant", "content": visible})
            save_messages(messages_path, messages)

            if category == "math_physics":
                if setting == "pure":
                    (attempt_dir / "final_answer.md").write_text(visible, encoding="utf-8")
                    log_attempt_meta("completed")
                    return "completed"
                # tool setting
                blocks = extract_python_blocks(visible)
                if not blocks or visible.lstrip().startswith("FINAL"):
                    (attempt_dir / "final_answer.md").write_text(visible, encoding="utf-8")
                    log_attempt_meta("completed")
                    return "completed"
                if code_turns >= cfg["max_math_tool_turns"]:
                    log_attempt_meta("turn_limit", f"max tool turns {cfg['max_math_tool_turns']} reached")
                    return "turn_limit"
                code = blocks[0]
                code_turns += 1
                (tool_dir / f"step_{code_turns:02d}_code.py").write_text(code, encoding="utf-8")
                chk = check_code(code, "math_tool")
                if not chk.syntax_ok:
                    result = {"syntax_error": chk.syntax_message}
                    feedback = "语法检查未通过，未执行：\n" + chk.syntax_message
                elif chk.dangerous:
                    atomic_write_json(tool_dir / f"step_{code_turns:02d}_result.json", {"dangerous": True, "reason": chk.reason})
                    raise DangerousCode(chk.reason)
                else:
                    result = run_in_sandbox(sandbox, code=code, timeout=cfg["code_timeout"])
                    atomic_write_json(tool_dir / f"step_{code_turns:02d}_result.json", result)
                    feedback = format_feedback(result, cfg["feedback_limit"])
                (tool_dir / f"step_{code_turns:02d}_feedback.txt").write_text(feedback, encoding="utf-8")
                messages.append({"role": "user", "content": feedback})
                save_messages(messages_path, messages)
                continue

            if category == "science":
                (attempt_dir / "final_answer.md").write_text(visible, encoding="utf-8")
                log_attempt_meta("completed")
                return "completed"

            if category == "coding":
                blocks = extract_python_blocks(visible)
                if not blocks:
                    if code_turns == 0 and no_code_reminders < cfg["max_no_code_reminders"]:
                        no_code_reminders += 1
                        messages.append({
                            "role": "user",
                            "content": "请把完整的 solution.py 放在一个 ```python 代码块里发给我。",
                        })
                        save_messages(messages_path, messages)
                        continue
                    (attempt_dir / "final_answer.md").write_text(visible, encoding="utf-8")
                    log_attempt_meta("completed")
                    return "completed"
                if code_turns >= cfg["max_coding_submissions"]:
                    log_attempt_meta("turn_limit", f"max coding submissions {cfg['max_coding_submissions']} reached")
                    return "turn_limit"
                code = blocks[-1]
                code_turns += 1
                (tool_dir / f"submission_{code_turns:02d}.py").write_text(code, encoding="utf-8")
                chk = check_code(code, "coding")
                if not chk.syntax_ok:
                    latest_solution_syntax_ok = False
                    feedback = "语法检查未通过，未执行：\n" + chk.syntax_message
                    (tool_dir / f"submission_{code_turns:02d}_feedback.txt").write_text(feedback, encoding="utf-8")
                    atomic_write_json(tool_dir / f"submission_{code_turns:02d}_result.json", {"syntax_error": chk.syntax_message})
                elif chk.dangerous:
                    atomic_write_json(tool_dir / f"submission_{code_turns:02d}_result.json", {"dangerous": True, "reason": chk.reason})
                    raise DangerousCode(chk.reason)
                else:
                    latest_solution = code
                    latest_solution_syntax_ok = True
                    (sandbox / "solution.py").write_text(code, encoding="utf-8")
                    (sandbox / "smoke.py").write_text(SMOKE_TESTS[qid], encoding="utf-8")
                    result = run_in_sandbox(sandbox, script="smoke.py", timeout=cfg["code_timeout"])
                    atomic_write_json(tool_dir / f"submission_{code_turns:02d}_result.json", result)
                    feedback = format_feedback(result, cfg["feedback_limit"])
                    (tool_dir / f"submission_{code_turns:02d}_feedback.txt").write_text(feedback, encoding="utf-8")
                messages.append({"role": "user", "content": feedback})
                save_messages(messages_path, messages)
                continue

            if category == "agent":
                blocks = extract_python_blocks(visible)
                if not blocks:
                    (attempt_dir / "final_answer.md").write_text(visible, encoding="utf-8")
                    log_attempt_meta("completed")
                    return "completed"
                if code_turns >= cfg["max_agent_actions"]:
                    log_attempt_meta("turn_limit", f"max agent actions {cfg['max_agent_actions']} reached")
                    return "turn_limit"
                code = blocks[0]
                code_turns += 1
                (tool_dir / f"action_{code_turns:02d}.py").write_text(code, encoding="utf-8")
                chk = check_code(code, "agent")
                if not chk.syntax_ok:
                    feedback = "语法检查未通过，未执行：\n" + chk.syntax_message
                    atomic_write_json(tool_dir / f"action_{code_turns:02d}_result.json", {"syntax_error": chk.syntax_message})
                elif chk.dangerous:
                    atomic_write_json(tool_dir / f"action_{code_turns:02d}_result.json", {"dangerous": True, "reason": chk.reason})
                    raise DangerousCode(chk.reason)
                else:
                    result = run_in_sandbox(sandbox, code=code, timeout=cfg["code_timeout"])
                    atomic_write_json(tool_dir / f"action_{code_turns:02d}_result.json", result)
                    feedback = format_feedback(result, cfg["feedback_limit"])
                (tool_dir / f"action_{code_turns:02d}_feedback.txt").write_text(feedback, encoding="utf-8")
                messages.append({"role": "user", "content": feedback})
                save_messages(messages_path, messages)
                continue

            raise RuntimeError(f"unknown category {category}")

    except DangerousCode as exc:
        log_attempt_meta("dangerous_code", exc.reason)
        raise
    except ContextLimit as exc:
        log_attempt_meta("context_limit", str(exc))
        return "context_limit"
    except WatchdogAbort as exc:
        log_attempt_meta("watchdog_abort", exc.reason)
        raise
    except ServerProblem as exc:
        log_attempt_meta("server_problem", str(exc))
        raise
    except ApiError as exc:
        # save body already in exception; classify context errors
        body = exc.body or ""
        low = body.lower()
        if exc.status in (413, 422) or any(w in low for w in ("context", "too long", "max length", "token limit", "exceed")):
            status = "context_limit"
        else:
            status = "api_error"
        log_attempt_meta(status, str(exc))
        if status == "context_limit":
            return "context_limit"
        raise
    except Exception as exc:  # noqa: BLE001
        tb = traceback.format_exc()
        log_attempt_meta("harness_error", f"{type(exc).__name__}: {exc}\n{tb}")
        raise


def load_specs(path: Path) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))


def init_state(runs_dir: Path, specs: list[dict], cfg: dict, base_url: str, model_id: str) -> dict:
    runs_dir.mkdir(parents=True, exist_ok=True)
    state_path = runs_dir / "state.json"
    if state_path.exists():
        state = json.loads(state_path.read_text(encoding="utf-8"))
    else:
        state = {
            "created_at": now_iso(),
            "base_url": base_url,
            "model_id": model_id,
            "config": cfg,
            "order": [s["run_id"] for s in specs],
            "runs": {},
            "status": "running",
        }
    state["order"] = [s["run_id"] for s in specs]
    state["model_id"] = model_id
    state["base_url"] = base_url
    state["config"] = cfg
    state.setdefault("runs", {})
    for s in specs:
        rid = s["run_id"]
        if rid not in state["runs"]:
            state["runs"][rid] = {
                "status": "pending", "attempts": 0, "last_attempt_dir": None,
                "updated_at": now_iso(),
            }
        elif state["runs"][rid].get("status") in ("running", "waiting_server"):
            # Crash recovery: count the interrupted attempt; retry if budget remains.
            if state["runs"][rid].get("attempts", 0) >= cfg["max_attempts"]:
                state["runs"][rid]["status"] = "interrupted"
            else:
                state["runs"][rid]["status"] = "pending"
            state["runs"][rid]["updated_at"] = now_iso()
    return state


def save_state(runs_dir: Path, state: dict) -> None:
    state["updated_at"] = now_iso()
    atomic_write_json(runs_dir / "state.json", state)


def run_daemon(args) -> int:
    cfg = dict(DEFAULT_CONFIG)
    if args.config:
        cfg.update(json.loads(Path(args.config).read_text(encoding="utf-8")))
    runs_dir = Path(args.runs_dir).resolve()
    runs_dir.mkdir(parents=True, exist_ok=True)
    lock_path = runs_dir / "daemon.lock"
    lock_fh = open(lock_path, "w", encoding="utf-8")
    try:
        fcntl.flock(lock_fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("another daemon is already running", file=sys.stderr)
        return 3

    specs = load_specs(Path(args.specs).resolve())
    state = init_state(runs_dir, specs, cfg, args.base_url, args.model_id)
    events_path = runs_dir / "events.jsonl"
    save_state(runs_dir, state)

    # If all runs are already finished, stop immediately.
    def run_finished(rid: str) -> bool:
        return state["runs"][rid]["status"] in ALL_DONE_STATUSES

    if all(run_finished(s["run_id"]) for s in specs):
        state["status"] = "all_done"
        state["finished_at"] = now_iso()
        save_state(runs_dir, state)
        append_event(events_path, {"event": "all_done", "runs": len(specs)})
        return 0

    wait_for_health(args.base_url, args.model_id, events_path, None, cfg)
    append_event(events_path, {"event": "daemon_start", "runs": len(specs), "model_id": args.model_id})

    for spec in specs:
        rid = spec["run_id"]
        rstate = state["runs"][rid]
        if run_finished(rid):
            continue
        run_dir = runs_dir / rid
        run_dir.mkdir(parents=True, exist_ok=True)

        while rstate["status"] not in ALL_DONE_STATUSES:
            if rstate["attempts"] >= cfg["max_attempts"]:
                rstate["status"] = "server_unavailable"
                rstate["updated_at"] = now_iso()
                save_state(runs_dir, state)
                append_event(events_path, {"event": "run_give_up", "run_id": rid, "attempts": rstate["attempts"]})
                break

            attempt_no = rstate["attempts"] + 1
            rstate["attempts"] = attempt_no
            rstate["status"] = "running"
            rstate["updated_at"] = now_iso()
            attempt_dir = run_dir / "attempts" / f"attempt_{attempt_no:02d}"
            rstate["last_attempt_dir"] = str(attempt_dir)
            save_state(runs_dir, state)
            append_event(events_path, {"event": "attempt_start", "run_id": rid, "attempt": attempt_no})

            try:
                status = run_attempt(spec, attempt_dir, cfg, args.base_url, args.model_id, events_path, rid)
                rstate["status"] = status
                rstate["updated_at"] = now_iso()
                if status == "completed":
                    (attempt_dir / "STATUS").write_text("completed\n", encoding="utf-8")
                save_state(runs_dir, state)
                append_event(events_path, {"event": "attempt_finished", "run_id": rid, "attempt": attempt_no, "status": status})
                break
            except DangerousCode as exc:
                rstate["status"] = "dangerous_code"
                rstate["error"] = exc.reason
                rstate["updated_at"] = now_iso()
                save_state(runs_dir, state)
                append_event(events_path, {"event": "dangerous_code", "run_id": rid, "attempt": attempt_no, "reason": exc.reason})
                break
            except WatchdogAbort as exc:
                append_event(events_path, {"event": "watchdog_abort", "run_id": rid, "attempt": attempt_no, "reason": exc.reason})
                if attempt_no >= cfg["max_attempts"]:
                    rstate["status"] = "watchdog_abort"
                    rstate["error"] = exc.reason
                    rstate["updated_at"] = now_iso()
                    save_state(runs_dir, state)
                    break
                rstate["status"] = "pending"
                rstate["updated_at"] = now_iso()
                save_state(runs_dir, state)
                time.sleep(cfg["cooldown_after_abort"])
                continue
            except ServerProblem as exc:
                append_event(events_path, {"event": "server_problem", "run_id": rid, "attempt": attempt_no, "reason": str(exc)})
                rstate["status"] = "waiting_server"
                rstate["updated_at"] = now_iso()
                save_state(runs_dir, state)
                wait_for_health(args.base_url, args.model_id, events_path, rid, cfg)
                time.sleep(cfg["cooldown_after_abort"])
                if attempt_no >= cfg["max_attempts"]:
                    rstate["status"] = "server_unavailable"
                    rstate["error"] = str(exc)
                    rstate["updated_at"] = now_iso()
                    save_state(runs_dir, state)
                    break
                rstate["status"] = "pending"
                rstate["updated_at"] = now_iso()
                save_state(runs_dir, state)
                continue
            except ApiError as exc:
                # run_attempt handles context_limit internally; other API errors land here
                rstate["status"] = "api_error"
                rstate["error"] = str(exc)
                rstate["updated_at"] = now_iso()
                save_state(runs_dir, state)
                append_event(events_path, {"event": "api_error", "run_id": rid, "attempt": attempt_no, "reason": str(exc)})
                break
            except Exception as exc:  # noqa: BLE001
                tb = traceback.format_exc()
                append_event(events_path, {"event": "harness_error", "run_id": rid, "attempt": attempt_no, "reason": f"{type(exc).__name__}: {exc}", "traceback": tb})
                rstate["status"] = "harness_error"
                rstate["error"] = f"{type(exc).__name__}: {exc}"
                rstate["updated_at"] = now_iso()
                save_state(runs_dir, state)
                break

        # Write per-run final status (no grading)
        final = {
            "run_id": rid,
            "qid": spec["qid"],
            "category": spec["category"],
            "setting": spec["setting"],
            "status": rstate["status"],
            "attempts": rstate["attempts"],
            "last_attempt_dir": rstate.get("last_attempt_dir"),
            "error": rstate.get("error"),
            "finished_at": now_iso(),
            "graded": False,
        }
        atomic_write_json(run_dir / "final.json", final)

    all_done = all(run_finished(s["run_id"]) for s in specs)
    state["status"] = "all_done" if all_done else "stopped_with_pending"
    state["finished_at"] = now_iso()
    save_state(runs_dir, state)
    append_event(events_path, {"event": state["status"], "runs": len(specs)})
    print(json.dumps({"status": state["status"], "runs": {rid: state["runs"][rid]["status"] for rid in state["order"]}}, ensure_ascii=False, indent=2))
    return 0 if all_done else 1


def build_arg_parser():
    p = argparse.ArgumentParser()
    p.add_argument("--base-url", default=DEFAULT_BASE_URL)
    p.add_argument("--model-id", default=DEFAULT_MODEL_ID)
    p.add_argument("--specs", default=str(DEFAULT_SPECS))
    p.add_argument("--runs-dir", default=str(DEFAULT_RUNS))
    p.add_argument("--config", default=None, help="optional JSON overriding DEFAULT_CONFIG")
    return p


def main(argv=None):
    args = build_arg_parser().parse_args(argv)
    return run_daemon(args)


if __name__ == "__main__":
    raise SystemExit(main())
