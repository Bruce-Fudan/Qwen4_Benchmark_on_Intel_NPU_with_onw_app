"""Deterministic discrete-time, event-driven DAG workflow scheduler.

Public API:
    schedule_workflow(tasks: list[dict], max_workers: int) -> dict

Only the Python standard library is used.
"""


class ScheduleError(Exception):
    """Raised when workflow description or parameters are invalid."""


def _require_int(value, name, minimum=None, exclusive_positive=False):
    """Validate that value is a plain int (bool rejected) with optional bound."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise ScheduleError("%s must be an int" % name)
    if exclusive_positive and value <= 0:
        raise ScheduleError("%s must be positive" % name)
    if minimum is not None and value < minimum:
        raise ScheduleError("%s must be >= %d" % (name, minimum))
    return value


def schedule_workflow(tasks, max_workers):
    # ------------------------- validation -------------------------
    if not isinstance(tasks, list):
        raise ScheduleError("tasks must be a list of task dicts")
    _require_int(max_workers, "max_workers", exclusive_positive=True)

    specs = {}
    seen_ids = set()
    for i, task in enumerate(tasks):
        if not isinstance(task, dict):
            raise ScheduleError("tasks[%d] must be a dict" % i)

        tid = task.get("id")
        if not isinstance(tid, str) or tid == "":
            raise ScheduleError("tasks[%d]: 'id' must be a non-empty str" % i)
        if tid in seen_ids:
            raise ScheduleError("duplicate task id: %r" % tid)
        seen_ids.add(tid)

        deps_raw = task.get("deps", [])
        if not isinstance(deps_raw, list):
            raise ScheduleError("task %r: 'deps' must be a list" % tid)
        deps = set()
        for d in deps_raw:
            if not isinstance(d, str):
                raise ScheduleError("task %r: dependency id must be a str" % tid)
            if d == tid:
                raise ScheduleError("task %r: cannot depend on itself" % tid)
            deps.add(d)  # duplicates collapse

        duration = _require_int(task.get("duration"), "duration of %r" % tid,
                                exclusive_positive=True)
        priority = _require_int(task.get("priority", 0), "priority of %r" % tid)
        max_retries = _require_int(task.get("max_retries", 0),
                                   "max_retries of %r" % tid, minimum=0)
        fail_attempts = _require_int(task.get("fail_attempts", 0),
                                     "fail_attempts of %r" % tid, minimum=0)

        specs[tid] = {
            "deps": deps,
            "duration": duration,
            "priority": priority,
            "max_retries": max_retries,
            "fail_attempts": fail_attempts,
        }

    for tid, spec in specs.items():
        for d in spec["deps"]:
            if d not in seen_ids:
                raise ScheduleError("task %r: unknown dependency %r" % (tid, d))

    # Cycle detection (Kahn's algorithm).
    indegree = {tid: 0 for tid in specs}
    dependents = {tid: [] for tid in specs}
    for tid, spec in specs.items():
        for d in spec["deps"]:
            indegree[tid] += 1
            dependents[d].append(tid)
    queue = [tid for tid in specs if indegree[tid] == 0]
    settled = 0
    while queue:
        u = queue.pop()
        settled += 1
        for v in dependents[u]:
            indegree[v] -= 1
            if indegree[v] == 0:
                queue.append(v)
    if settled != len(specs):
        raise ScheduleError("dependency graph contains a cycle")

    # ------------------------- simulation -------------------------
    pending_deps = {tid: len(spec["deps"]) for tid, spec in specs.items()}
    attempts_started = {tid: 0 for tid in specs}
    ready = set(tid for tid in specs if pending_deps[tid] == 0)
    running = []  # entries: (end, start, task_id, attempt)
    attempt_records = []
    succeeded = set()
    failed = set()

    def schedule(now):
        """Start attempts with idle workers: priority desc, then id asc."""
        while ready and len(running) < max_workers:
            tid = min(ready, key=lambda x: (-specs[x]["priority"], x))
            ready.remove(tid)
            attempts_started[tid] += 1
            attempt = attempts_started[tid]
            running.append((now + specs[tid]["duration"], now, tid, attempt))

    def completion_key(entry):
        # not used for ordering of the result; kept explicit for clarity
        return entry

    now = 0
    while True:
        # Completions at `now` have already been processed (or it is t=0),
        # so this is the scheduling step of the current event time.
        schedule(now)
        if not running:
            # No running work and (necessarily) no ready work: simulation ends.
            break

        now = min(entry[0] for entry in running)
        still_running = []
        for end, start, tid, attempt in running:
            if end > now:
                still_running.append((end, start, tid, attempt))
                continue

            spec = specs[tid]
            ok = attempt > spec["fail_attempts"]
            attempt_records.append({
                "task_id": tid,
                "attempt": attempt,
                "start": start,
                "end": end,
                "status": "success" if ok else "failed",
            })
            if ok:
                succeeded.add(tid)
                for dep in dependents[tid]:
                    pending_deps[dep] -= 1
                    if pending_deps[dep] == 0:
                        ready.add(dep)
            else:
                if attempt <= spec["max_retries"]:
                    ready.add(tid)  # eligible for retry; competes normally
                else:
                    failed.add(tid)  # permanent failure; dependents skipped
        running = still_running

    attempt_records.sort(key=lambda r: (r["start"], r["task_id"], r["attempt"]))
    makespan = max((r["end"] for r in attempt_records), default=0)

    task_status = {}
    for tid in sorted(specs):
        if tid in succeeded:
            task_status[tid] = "success"
        elif tid in failed:
            task_status[tid] = "failed"
        else:
            task_status[tid] = "skipped"

    return {
        "makespan": makespan,
        "attempts": attempt_records,
        "task_status": task_status,
    }
