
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
