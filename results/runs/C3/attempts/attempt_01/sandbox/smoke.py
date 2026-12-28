
from solution import schedule_workflow

r = schedule_workflow([
    {"id": "a", "duration": 2},
    {"id": "b", "duration": 1, "deps": ["a"], "priority": 5},
    {"id": "c", "duration": 1, "priority": 1},
], max_workers=2)
assert r["makespan"] == 3
assert r["task_status"] == {"a": "success", "b": "success", "c": "success"}
print("smoke C3 ok")
