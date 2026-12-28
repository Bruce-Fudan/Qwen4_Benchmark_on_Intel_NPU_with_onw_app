"""Reference solution for C3: deterministic DAG workflow scheduler."""
from __future__ import annotations

from typing import Any


class ScheduleError(Exception):
    pass


def _is_int(x: Any) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def schedule_workflow(tasks: list[dict[str, Any]], max_workers: int) -> dict[str, Any]:
    if not _is_int(max_workers) or max_workers < 1:
        raise ScheduleError("max_workers must be an integer >= 1")
    if not isinstance(tasks, list):
        raise ScheduleError("tasks must be a list")

    info: dict[str, dict[str, Any]] = {}
    for raw in tasks:
        if not isinstance(raw, dict):
            raise ScheduleError("each task must be a dict")
        if "id" not in raw or not isinstance(raw["id"], str) or raw["id"] == "":
            raise ScheduleError("task id must be a non-empty str")
        tid = raw["id"]
        if tid in info:
            raise ScheduleError(f"duplicate task id: {tid}")
        if "duration" not in raw or not _is_int(raw["duration"]) or raw["duration"] <= 0:
            raise ScheduleError(f"task {tid}: duration must be a positive integer")
        deps = raw.get("deps", [])
        if not isinstance(deps, list):
            raise ScheduleError(f"task {tid}: deps must be a list")
        dep_set: set[str] = set()
        for d in deps:
            if not isinstance(d, str):
                raise ScheduleError(f"task {tid}: dependencies must be strings")
            dep_set.add(d)
        priority = raw.get("priority", 0)
        if not _is_int(priority):
            raise ScheduleError(f"task {tid}: priority must be an integer")
        max_retries = raw.get("max_retries", 0)
        if not _is_int(max_retries) or max_retries < 0:
            raise ScheduleError(f"task {tid}: max_retries must be an integer >= 0")
        fail_attempts = raw.get("fail_attempts", 0)
        if not _is_int(fail_attempts) or fail_attempts < 0:
            raise ScheduleError(f"task {tid}: fail_attempts must be an integer >= 0")
        info[tid] = {
            "duration": raw["duration"],
            "deps": dep_set,
            "priority": priority,
            "max_retries": max_retries,
            "fail_attempts": fail_attempts,
        }

    # validate dependencies and build graph
    dependents: dict[str, list[str]] = {tid: [] for tid in info}
    for tid, meta in info.items():
        for d in meta["deps"]:
            if d not in info:
                raise ScheduleError(f"task {tid}: unknown dependency {d}")
            if d == tid:
                raise ScheduleError(f"task {tid}: self dependency")
            dependents[d].append(tid)

    # cycle detection (Kahn)
    indeg = {tid: len(meta["deps"]) for tid, meta in info.items()}
    queue = [tid for tid, deg in indeg.items() if deg == 0]
    visited = 0
    while queue:
        u = queue.pop()
        visited += 1
        for v in dependents[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                queue.append(v)
    if visited != len(info):
        raise ScheduleError("dependency graph contains a cycle")

    state = {tid: "pending" for tid in info}
    attempts_used = {tid: 0 for tid in info}
    remaining_deps = {tid: len(meta["deps"]) for tid, meta in info.items()}
    ready: set[str] = {tid for tid, deg in remaining_deps.items() if deg == 0}
    running: list[dict[str, Any]] = []
    log: list[dict[str, Any]] = []
    t = 0

    def start_ready() -> None:
        free = max_workers - len(running)
        if free <= 0:
            return
        candidates = sorted(ready, key=lambda x: (-info[x]["priority"], x))
        for tid in candidates[:free]:
            ready.remove(tid)
            attempts_used[tid] += 1
            attempt_no = attempts_used[tid]
            end = t + info[tid]["duration"]
            running.append(
                {"task_id": tid, "attempt": attempt_no, "start": t, "end": end}
            )

    while True:
        start_ready()
        if not running:
            break
        # advance to next completion time
        t = min(entry["end"] for entry in running)
        completed = [entry for entry in running if entry["end"] == t]
        running = [entry for entry in running if entry["end"] != t]
        completed.sort(key=lambda e: (e["task_id"], e["attempt"]))
        for entry in completed:
            tid = entry["task_id"]
            attempt_no = entry["attempt"]
            failed = attempt_no <= info[tid]["fail_attempts"]
            status = "failed" if failed else "success"
            log.append(
                {
                    "task_id": tid,
                    "attempt": attempt_no,
                    "start": entry["start"],
                    "end": entry["end"],
                    "status": status,
                }
            )
            if failed:
                if attempt_no <= info[tid]["max_retries"]:
                    ready.add(tid)  # retry becomes ready at same time t
                else:
                    state[tid] = "failed"
            else:
                state[tid] = "success"
                for dep in dependents[tid]:
                    if state[dep] == "pending":
                        remaining_deps[dep] -= 1
                        if remaining_deps[dep] == 0:
                            ready.add(dep)

    for tid in info:
        if state[tid] == "pending":
            state[tid] = "skipped"

    log.sort(key=lambda e: (e["start"], e["task_id"], e["attempt"]))
    return {
        "makespan": max((e["end"] for e in log), default=0),
        "attempts": log,
        "task_status": {tid: state[tid] for tid in sorted(info)},
    }
