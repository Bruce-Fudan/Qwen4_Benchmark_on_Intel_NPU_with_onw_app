"""Snapshot Isolation (SI) + first-committer-wins in-memory key-value store.

Single process, single thread usage; interleaving is simulated by calling
methods of different transaction objects in an interleaved order.

Implementation notes:
- Each key maps to a version chain: a list of (commit_version, value) pairs in
  strictly increasing order, where value is None for a committed tombstone.
- A transaction captures the store's commit counter at begin() as its snapshot
  and may only see versions <= snapshot, overlaid with its own write set.
- At commit time, first-committer-wins is enforced by checking that no key in
  the transaction's write set has a committed version greater than the
  snapshot (any write or delete after the snapshot counts as a modification).
"""

from __future__ import annotations


class TransactionError(RuntimeError):
    """Raised for operations on transactions that are no longer active."""


def _require_str(name: str, value: object) -> None:
    if not isinstance(value, str):
        raise TypeError(
            f"{name} must be str, got {type(value).__name__}"
        )


class Transaction:
    """A single transaction. Created via KVStore.begin(), never directly."""

    __slots__ = ("_store", "_snapshot", "_writes", "_finished", "_committed")

    def __init__(self, store: "KVStore") -> None:
        self._store = store
        # Commit counter value at begin() time: this transaction sees only
        # versions <= _snapshot from the committed state.
        self._snapshot: int = store._clock
        # Own write set: key -> value (str) or None for a tombstone.
        self._writes: dict[str, str | None] = {}
        self._finished: bool = False
        self._committed: bool = False

    # ------------------------------------------------------------------ #
    # internals
    # ------------------------------------------------------------------ #
    def _check_active(self) -> None:
        if self._finished:
            raise TransactionError(
                "transaction is finished (committed, rolled back or aborted)"
            )

    # ------------------------------------------------------------------ #
    # public API
    # ------------------------------------------------------------------ #
    def get(self, key: str) -> str | None:
        self._check_active()
        _require_str("key", key)
        if key in self._writes:
            return self._writes[key]
        return self._store._committed_value(key, self._snapshot)

    def set(self, key: str, value: str) -> None:
        self._check_active()
        _require_str("key", key)
        _require_str("value", value)
        self._writes[key] = value

    def delete(self, key: str) -> None:
        self._check_active()
        _require_str("key", key)
        # Record a tombstone in the write set even if the key does not exist.
        self._writes[key] = None

    def scan(self, prefix: str = "") -> list[tuple[str, str]]:
        self._check_active()
        _require_str("prefix", prefix)
        result: dict[str, str] = {}
        # Committed state as of this transaction's snapshot.
        for k, chain in self._store._data.items():
            if not k.startswith(prefix):
                continue
            for i in range(len(chain) - 1, -1, -1):
                version, value = chain[i]
                if version <= self._snapshot:
                    if value is not None:
                        result[k] = value
                    break
        # Overlay own writes (including deletions).
        for k, value in self._writes.items():
            if not k.startswith(prefix):
                continue
            if value is None:
                result.pop(k, None)
            else:
                result[k] = value
        return sorted(result.items())

    def commit(self) -> bool:
        self._check_active()
        store = self._store
        # First-committer-wins conflict check on the whole write set.
        snapshot = self._snapshot
        for k in self._writes:
            chain = store._data.get(k)
            if chain is not None and chain[-1][0] > snapshot:
                # Key was written or deleted by another transaction that
                # committed after this transaction's snapshot.
                self._finished = True
                self._committed = False
                self._writes.clear()
                return False
        # No conflict: atomically publish the write set.
        store._clock += 1
        version = store._clock
        for k, value in self._writes.items():
            store._data.setdefault(k, []).append((version, value))
        self._finished = True
        self._committed = True
        return True

    def rollback(self) -> None:
        if self._finished:
            return  # safe no-op
        self._finished = True
        self._committed = False
        self._writes.clear()


class KVStore:
    """In-memory key-value store with snapshot isolation."""

    __slots__ = ("_clock", "_data")

    def __init__(self) -> None:
        # Monotonic commit counter; 0 means "nothing committed yet".
        self._clock: int = 0
        # key -> list of (version, value) pairs, versions strictly increasing.
        # value is None for a committed tombstone (deleted key).
        self._data: dict[str, list[tuple[int, str | None]]] = {}

    def begin(self) -> Transaction:
        return Transaction(self)

    def dump(self) -> dict[str, str]:
        out: dict[str, str] = {}
        for k, chain in self._data.items():
            _, value = chain[-1]
            if value is not None:
                out[k] = value
        return out

    # ------------------------------------------------------------------ #
    # internals
    # ------------------------------------------------------------------ #
    def _committed_value(self, key: str, snapshot: int) -> str | None:
        """Latest committed value of key as of `snapshot`, or None."""
        chain = self._data.get(key)
        if chain is None:
            return None
        for i in range(len(chain) - 1, -1, -1):
            version, value = chain[i]
            if version <= snapshot:
                return value
        return None


if __name__ == "__main__":
    # Smoke test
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
    print("smoke test ok")
