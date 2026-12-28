import pytest

from solution import ScheduleError, schedule_workflow


def att(task_id, attempt, start, end, status="success"):
    return {"task_id": task_id, "attempt": attempt, "start": start, "end": end, "status": status}


def test_empty():
    assert schedule_workflow([], 2) == {"makespan": 0, "attempts": [], "task_status": {}}


def test_single():
    r = schedule_workflow([{"id": "a", "duration": 3}], 1)
    assert r == {
        "makespan": 3,
        "attempts": [att("a", 1, 0, 3)],
        "task_status": {"a": "success"},
    }


def test_chain():
    tasks = [
        {"id": "a", "duration": 2},
        {"id": "b", "duration": 3, "deps": ["a"]},
        {"id": "c", "duration": 1, "deps": ["b"]},
    ]
    r = schedule_workflow(tasks, 2)
    assert r["makespan"] == 6
    assert r["attempts"] == [att("a", 1, 0, 2), att("b", 1, 2, 5), att("c", 1, 5, 6)]
    assert r["task_status"] == {"a": "success", "b": "success", "c": "success"}


def test_diamond():
    tasks = [
        {"id": "a", "duration": 1},
        {"id": "b", "duration": 2, "deps": ["a"]},
        {"id": "c", "duration": 2, "deps": ["a"]},
        {"id": "d", "duration": 1, "deps": ["b", "c"]},
    ]
    r = schedule_workflow(tasks, 2)
    assert r["makespan"] == 4
    assert r["attempts"] == [
        att("a", 1, 0, 1), att("b", 1, 1, 3), att("c", 1, 1, 3), att("d", 1, 3, 4)
    ]


def test_priority_and_lexicographic_tiebreak():
    tasks = [
        {"id": "a", "duration": 2, "priority": 0},
        {"id": "b", "duration": 2, "priority": 5},
        {"id": "c", "duration": 2, "priority": 5},
        {"id": "d", "duration": 2, "priority": 1},
    ]
    r = schedule_workflow(tasks, 2)
    assert r["makespan"] == 4
    assert r["attempts"] == [
        att("b", 1, 0, 2), att("c", 1, 0, 2), att("a", 1, 2, 4), att("d", 1, 2, 4)
    ]


def test_unlocked_high_priority_gets_next_free_worker():
    tasks = [
        {"id": "a", "duration": 1, "priority": 0},
        {"id": "b", "duration": 1, "priority": 0},
        {"id": "c", "duration": 2, "priority": 10, "deps": ["a"]},
        {"id": "d", "duration": 1, "priority": 1},
    ]
    r = schedule_workflow(tasks, 2)
    assert r["makespan"] == 3
    assert r["attempts"] == [
        att("a", 1, 0, 1), att("d", 1, 0, 1), att("b", 1, 1, 2), att("c", 1, 1, 3)
    ]


def test_no_preemption():
    tasks = [
        {"id": "a", "duration": 5, "priority": 0},
        {"id": "b", "duration": 1, "priority": 0},
        {"id": "c", "duration": 1, "priority": 100, "deps": ["b"]},
    ]
    r = schedule_workflow(tasks, 2)
    assert r["makespan"] == 5
    assert r["attempts"] == [att("a", 1, 0, 5), att("b", 1, 0, 1), att("c", 1, 1, 2)]


def test_retry_then_success():
    tasks = [{"id": "a", "duration": 1, "max_retries": 2, "fail_attempts": 2}]
    r = schedule_workflow(tasks, 1)
    assert r["makespan"] == 3
    assert r["attempts"] == [
        att("a", 1, 0, 1, "failed"),
        att("a", 2, 1, 2, "failed"),
        att("a", 3, 2, 3, "success"),
    ]
    assert r["task_status"] == {"a": "success"}


def test_retry_competes_for_worker_by_priority():
    tasks = [
        {"id": "a", "duration": 2, "priority": 5, "max_retries": 1, "fail_attempts": 1},
        {"id": "b", "duration": 2, "priority": 0},
    ]
    r = schedule_workflow(tasks, 1)
    assert r["makespan"] == 6
    assert r["attempts"] == [
        att("a", 1, 0, 2, "failed"), att("a", 2, 2, 4), att("b", 1, 4, 6)
    ]


def test_permanent_failure_skips_dependents():
    tasks = [
        {"id": "a", "duration": 1, "priority": 10, "max_retries": 1, "fail_attempts": 5},
        {"id": "e", "duration": 1, "priority": 0},
        {"id": "b", "duration": 1, "deps": ["a"]},
        {"id": "c", "duration": 1, "deps": ["b"]},
        {"id": "d", "duration": 1, "deps": ["a"]},
    ]
    r = schedule_workflow(tasks, 2)
    assert r["makespan"] == 2
    assert r["attempts"] == [
        att("a", 1, 0, 1, "failed"), att("e", 1, 0, 1), att("a", 2, 1, 2, "failed")
    ]
    assert r["task_status"] == {
        "a": "failed", "b": "skipped", "c": "skipped", "d": "skipped", "e": "success"
    }


def test_partial_failure_other_branch_succeeds():
    tasks = [
        {"id": "a", "duration": 1},
        {"id": "b", "duration": 1, "deps": ["a"], "priority": 5, "fail_attempts": 1},
        {"id": "c", "duration": 1, "deps": ["b"]},
        {"id": "d", "duration": 1, "deps": ["a"]},
    ]
    r = schedule_workflow(tasks, 2)
    assert r["makespan"] == 2
    assert r["attempts"] == [
        att("a", 1, 0, 1), att("b", 1, 1, 2, "failed"), att("d", 1, 1, 2)
    ]
    assert r["task_status"] == {"a": "success", "b": "failed", "c": "skipped", "d": "success"}


def test_fail_attempts_beyond_retries_exhausts():
    tasks = [{"id": "a", "duration": 1, "max_retries": 2, "fail_attempts": 99}]
    r = schedule_workflow(tasks, 1)
    assert r["makespan"] == 3
    assert [x["status"] for x in r["attempts"]] == ["failed", "failed", "failed"]
    assert r["task_status"] == {"a": "failed"}


def test_duplicate_deps_and_missing_defaults():
    tasks = [
        {"id": "a", "duration": 2},
        {"id": "b", "duration": 3, "deps": ["a", "a"], "extra": "ignored"},
    ]
    r = schedule_workflow(tasks, 1)
    assert r["makespan"] == 5
    assert r["attempts"] == [att("a", 1, 0, 2), att("b", 1, 2, 5)]
    assert r["task_status"] == {"a": "success", "b": "success"}


def test_negative_priority_allowed_and_ordered():
    tasks = [
        {"id": "a", "duration": 1, "priority": -5},
        {"id": "b", "duration": 1, "priority": -1},
        {"id": "c", "duration": 1, "priority": -3},
    ]
    r = schedule_workflow(tasks, 1)
    assert [x["task_id"] for x in r["attempts"]] == ["b", "c", "a"]
    assert [x["start"] for x in r["attempts"]] == [0, 1, 2]


def test_retry_unlocks_failure_then_dependent_waits():
    # b depends on a; a fails twice then succeeds, b starts after final success
    tasks = [
        {"id": "a", "duration": 2, "max_retries": 2, "fail_attempts": 2},
        {"id": "b", "duration": 1, "deps": ["a"], "priority": 100},
    ]
    r = schedule_workflow(tasks, 2)
    assert r["makespan"] == 7
    assert r["attempts"] == [
        att("a", 1, 0, 2, "failed"), att("a", 2, 2, 4, "failed"),
        att("a", 3, 4, 6), att("b", 1, 6, 7),
    ]


@pytest.mark.parametrize("bad", [
    0, -1, 1.5, True, "2", None,
])
def test_invalid_max_workers(bad):
    with pytest.raises(ScheduleError):
        schedule_workflow([], bad)


@pytest.mark.parametrize("tasks", [
    None,
    {},
    "abc",
    [1],
    [{}],
    [{"id": "", "duration": 1}],
    [{"id": 1, "duration": 1}],
    [{"id": "a", "duration": 1}, {"id": "a", "duration": 2}],
    [{"id": "a"}],
    [{"id": "a", "duration": 0}],
    [{"id": "a", "duration": -2}],
    [{"id": "a", "duration": 1.0}],
    [{"id": "a", "duration": True}],
    [{"id": "a", "duration": 1, "deps": "b"}],
    [{"id": "a", "duration": 1, "deps": [1]}],
    [{"id": "a", "duration": 1, "deps": ["missing"]}],
    [{"id": "a", "duration": 1, "deps": ["a"]}],
    [{"id": "a", "duration": 1, "priority": 1.5}],
    [{"id": "a", "duration": 1, "priority": True}],
    [{"id": "a", "duration": 1, "max_retries": -1}],
    [{"id": "a", "duration": 1, "max_retries": 1.0}],
    [{"id": "a", "duration": 1, "fail_attempts": -1}],
    [{"id": "a", "duration": 1, "fail_attempts": False}],
])
def test_validation_errors(tasks):
    with pytest.raises(ScheduleError):
        schedule_workflow(tasks, 1)


def test_cycle_detection():
    with pytest.raises(ScheduleError):
        schedule_workflow([
            {"id": "a", "duration": 1, "deps": ["b"]},
            {"id": "b", "duration": 1, "deps": ["a"]},
        ], 1)
    with pytest.raises(ScheduleError):
        schedule_workflow([
            {"id": "a", "duration": 1, "deps": ["c"]},
            {"id": "b", "duration": 1, "deps": ["a"]},
            {"id": "c", "duration": 1, "deps": ["b"]},
        ], 2)


def test_larger_workflow_deterministic():
    tasks = []
    for i in range(40):
        deps = []
        if i >= 2:
            deps = [f"t{i-2:02d}"]
        tasks.append({"id": f"t{i:02d}", "duration": (i % 3) + 1, "priority": i % 4, "deps": deps})
    r = schedule_workflow(tasks, 4)
    assert set(r["task_status"]) == {f"t{i:02d}" for i in range(40)}
    assert all(s == "success" for s in r["task_status"].values())
    # all dependency constraints respected and no worker overlaps beyond 4
    by_id = {x["task_id"]: x for x in r["attempts"]}
    for t in tasks:
        for d in t["deps"]:
            assert by_id[t["id"]]["start"] >= by_id[d]["end"]
    events = []
    for x in r["attempts"]:
        events.append((x["start"], 1))
        events.append((x["end"], -1))
    # process ends before starts at same time so max concurrency <= 4
    events.sort(key=lambda e: (e[0], e[1]))
    cur = 0
    for _, delta in events:
        cur += delta
        assert cur <= 4
    assert r["makespan"] == max(x["end"] for x in r["attempts"])
