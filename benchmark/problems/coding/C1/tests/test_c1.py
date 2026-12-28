import pytest

from solution import KVStore, TransactionError


def test_basic_crud_and_dump():
    s = KVStore()
    t = s.begin()
    assert t.get("a") is None
    t.set("a", "1")
    t.set("b", "2")
    assert t.get("a") == "1"
    assert t.scan() == [("a", "1"), ("b", "2")]
    assert s.dump() == {}  # uncommitted invisible
    assert t.commit() is True
    assert s.dump() == {"a": "1", "b": "2"}


def test_snapshot_isolation_and_no_dirty_read():
    s = KVStore()
    t0 = s.begin()
    t0.set("x", "0")
    assert t0.commit()
    t1 = s.begin()
    t2 = s.begin()
    t2.set("x", "2")
    assert t2.commit() is True
    # t1 still sees snapshot x=0
    assert t1.get("x") == "0"
    assert t1.scan() == [("x", "0")]
    assert s.dump() == {"x": "2"}


def test_read_your_own_writes_and_delete():
    s = KVStore()
    t = s.begin()
    t.set("k", "v1")
    t.set("k", "v2")
    assert t.get("k") == "v2"
    t.delete("k")
    assert t.get("k") is None
    assert t.scan() == []
    assert t.commit() is True
    assert s.dump() == {}


def test_rollback_discards_writes_and_is_idempotent():
    s = KVStore()
    t = s.begin()
    t.set("a", "1")
    t.rollback()
    assert s.dump() == {}
    t.rollback()  # idempotent
    with pytest.raises(TransactionError):
        t.get("a")
    with pytest.raises(TransactionError):
        t.set("a", "2")
    with pytest.raises(TransactionError):
        t.commit()


def test_write_write_conflict_first_committer_wins():
    s = KVStore()
    t1 = s.begin()
    t2 = s.begin()
    t1.set("k", "1")
    t2.set("k", "2")
    assert t1.commit() is True
    assert t2.commit() is False
    assert s.dump() == {"k": "1"}
    with pytest.raises(TransactionError):
        t2.get("k")
    with pytest.raises(TransactionError):
        t2.commit()


def test_disjoint_writes_both_commit():
    s = KVStore()
    t1 = s.begin()
    t2 = s.begin()
    t1.set("a", "1")
    t2.set("b", "2")
    assert t1.commit() is True
    assert t2.commit() is True
    assert s.dump() == {"a": "1", "b": "2"}


def test_read_write_no_conflict():
    s = KVStore()
    t1 = s.begin()
    t1.set("a", "1")
    assert t1.commit()
    t2 = s.begin()
    assert t2.get("a") == "1"
    t1b = s.begin()
    t1b.set("a", "10")
    assert t1b.commit()
    t2.set("b", "2")
    assert t2.commit() is True  # read old snapshot but wrote disjoint key
    assert s.dump() == {"a": "10", "b": "2"}


def test_delete_conflicts_with_concurrent_write_and_vice_versa():
    s = KVStore()
    t0 = s.begin(); t0.set("k", "v"); t0.commit()
    t1 = s.begin(); t2 = s.begin()
    t1.delete("k")
    t2.set("k", "new")
    assert t1.commit() is True
    assert s.dump() == {}
    assert t2.commit() is False
    assert s.dump() == {}

    s2 = KVStore()
    a = s2.begin(); a.set("k", "v"); a.commit()
    b = s2.begin(); c = s2.begin()
    b.set("k", "new")
    c.delete("k")
    assert b.commit() is True
    assert c.commit() is False
    assert s2.dump() == {"k": "new"}


def test_delete_missing_key_conflicts_if_concurrently_created():
    s = KVStore()
    t1 = s.begin()
    t2 = s.begin()
    t1.delete("ghost")
    t2.set("ghost", "boo")
    assert t1.commit() is True
    assert t2.commit() is False
    assert s.dump() == {}


def test_delete_then_recreate_in_same_txn():
    s = KVStore()
    a = s.begin(); a.set("k", "v"); a.commit()
    t = s.begin()
    assert t.get("k") == "v"
    t.delete("k")
    assert t.get("k") is None
    t.set("k", "v2")
    assert t.get("k") == "v2"
    assert t.commit() is True
    assert s.dump() == {"k": "v2"}


def test_scan_prefix_and_sorted_snapshot():
    s = KVStore()
    t = s.begin()
    for k, v in [("b", "2"), ("a1", "11"), ("a2", "12"), ("c", "3")]:
        t.set(k, v)
    t.commit()
    r = s.begin()
    assert r.scan("a") == [("a1", "11"), ("a2", "12")]
    assert r.scan() == [("a1", "11"), ("a2", "12"), ("b", "2"), ("c", "3")]
    r.set("a0", "10")
    r.delete("a2")
    assert r.scan("a") == [("a0", "10"), ("a1", "11")]
    assert r.commit() is True
    assert s.dump() == {"a0": "10", "a1": "11", "b": "2", "c": "3"}


def test_scan_does_not_see_future_commits():
    s = KVStore()
    t1 = s.begin(); t1.set("a", "1"); t1.commit()
    r = s.begin()
    w = s.begin(); w.set("a", "2"); w.set("b", "3"); w.commit()
    assert r.scan() == [("a", "1")]
    assert r.get("b") is None


def test_empty_commit_always_succeeds_and_readonly_no_conflict():
    s = KVStore()
    t = s.begin()
    assert t.commit() is True
    s2 = KVStore()
    a = s2.begin(); b = s2.begin(); w = s2.begin()
    w.set("x", "1"); w.commit()
    assert a.commit() is True
    assert b.commit() is True


def test_operations_after_commit_raise():
    s = KVStore()
    t = s.begin(); t.set("a", "1"); t.commit()
    for fn in [lambda: t.get("a"), lambda: t.set("b", "2"), lambda: t.delete("a"),
               lambda: t.scan(), lambda: t.commit()]:
        with pytest.raises(TransactionError):
            fn()


def test_type_checks():
    s = KVStore()
    t = s.begin()
    with pytest.raises(TypeError):
        t.set(1, "x")
    with pytest.raises(TypeError):
        t.set("x", 1)
    with pytest.raises(TypeError):
        t.get(1)
    with pytest.raises(TypeError):
        t.delete(None)
    with pytest.raises(TypeError):
        t.scan(1)


def test_dump_is_a_copy():
    s = KVStore()
    t = s.begin(); t.set("a", "1"); t.commit()
    d = s.dump()
    d["a"] = "mutated"
    assert s.dump() == {"a": "1"}


def test_long_interleaving():
    s = KVStore()
    t = s.begin(); t.set("counter", "0"); t.commit()
    for i in range(1, 50):
        a = s.begin()
        b = s.begin()
        a.set("counter", str(i))
        b.set("other", str(i))
        assert a.commit() is True
        assert b.commit() is True
    assert s.dump()["counter"] == "49"
    assert s.dump()["other"] == "49"


def test_many_overlapping_writers_conflict_chain():
    s = KVStore()
    txs = [s.begin() for _ in range(5)]
    for i, t in enumerate(txs):
        t.set("k", str(i))
    results = [t.commit() for t in txs]
    assert results == [True, False, False, False, False]
    assert s.dump() == {"k": "0"}
