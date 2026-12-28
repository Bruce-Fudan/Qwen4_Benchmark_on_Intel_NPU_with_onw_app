"""Public smoke-test scripts for coding runs (operator-side only; no hidden tests)."""

SMOKE_TESTS = {
    "C1": r'''
from solution import KVStore

s = KVStore()
t = s.begin()
t.set("a", "1")
assert s.dump() == {}
assert t.get("a") == "1"
assert t.commit() is True
assert s.dump() == {"a": "1"}
t1, t2 = s.begin(), s.begin()
t1.set("a", "x")
t2.set("a", "y")
assert t1.commit() is True
assert t2.commit() is False
print("smoke C1 ok")
''',
    "C2": r'''
from solution import execute

T = {"t": [
    {"id": 1, "dept": "a", "x": 10},
    {"id": 2, "dept": "a", "x": 20},
    {"id": 3, "dept": "b", "x": None},
]}
assert execute(
    "SELECT dept, COUNT(*) AS n, SUM(x) AS s FROM t GROUP BY dept ORDER BY dept", T
) == [{"dept": "a", "n": 2, "s": 30}, {"dept": "b", "n": 1, "s": None}]
assert execute("SELECT id FROM t WHERE x IS NULL", T) == [{"id": 3}]
print("smoke C2 ok")
''',
    "C3": r'''
from solution import schedule_workflow

r = schedule_workflow([
    {"id": "a", "duration": 2},
    {"id": "b", "duration": 1, "deps": ["a"], "priority": 5},
    {"id": "c", "duration": 1, "priority": 1},
], max_workers=2)
assert r["makespan"] == 3
assert r["task_status"] == {"a": "success", "b": "success", "c": "success"}
print("smoke C3 ok")
''',
}
