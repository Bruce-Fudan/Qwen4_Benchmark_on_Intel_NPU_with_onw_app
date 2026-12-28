"""Reference solution for C1: snapshot-isolation MVCC key-value store."""
from __future__ import annotations

from typing import Any


class TransactionError(RuntimeError):
    pass


_DELETED = object()


class KVStore:
    def __init__(self) -> None:
        # key -> list[(commit_ts, value_or_DELETED)]
        self._versions: dict[str, list[tuple[int, Any]]] = {}
        self._next_ts = 1
        self._last_committed_ts = 0

    def begin(self) -> "Transaction":
        return Transaction(self, self._last_committed_ts)

    def dump(self) -> dict[str, str]:
        result: dict[str, str] = {}
        for key in self._versions:
            value = self._read_at(key, self._last_committed_ts)
            if value is not _DELETED:
                result[key] = value  # type: ignore[assignment]
        return result

    def _read_at(self, key: str, ts: int) -> Any:
        versions = self._versions.get(key)
        if not versions:
            return _DELETED
        # versions are appended in increasing commit timestamp order
        result: Any = _DELETED
        for cts, val in versions:
            if cts <= ts:
                result = val
            else:
                break
        return result

    def _latest_ts(self, key: str) -> int:
        versions = self._versions.get(key)
        return versions[-1][0] if versions else 0

    def _install(self, write_set: dict[str, Any], ts: int) -> None:
        for key, value in write_set.items():
            self._versions.setdefault(key, []).append((ts, value))

    def _commit(self, txn: "Transaction") -> bool:
        # conflict check
        for key in txn._writes:
            if self._latest_ts(key) > txn._snapshot_ts:
                return False
        ts = self._next_ts
        self._next_ts += 1
        self._last_committed_ts = ts
        self._install(txn._writes, ts)
        return True

    def _open_transactions(self) -> int:
        return 0


class Transaction:
    def __init__(self, store: KVStore, snapshot_ts: int) -> None:
        self._store = store
        self._snapshot_ts = snapshot_ts
        self._writes: dict[str, Any] = {}
        self._state = "active"  # active | committed | rolled_back

    def _ensure_active(self) -> None:
        if self._state != "active":
            raise TransactionError(f"transaction is {self._state}")

    def get(self, key: str) -> str | None:
        self._ensure_active()
        if not isinstance(key, str):
            raise TypeError("key must be str")
        if key in self._writes:
            val = self._writes[key]
            return None if val is _DELETED else val
        val = self._store._read_at(key, self._snapshot_ts)
        return None if val is _DELETED else val

    def set(self, key: str, value: str) -> None:
        self._ensure_active()
        if not isinstance(key, str) or not isinstance(value, str):
            raise TypeError("key and value must be str")
        self._writes[key] = value

    def delete(self, key: str) -> None:
        self._ensure_active()
        if not isinstance(key, str):
            raise TypeError("key must be str")
        self._writes[key] = _DELETED

    def scan(self, prefix: str = "") -> list[tuple[str, str]]:
        self._ensure_active()
        if not isinstance(prefix, str):
            raise TypeError("prefix must be str")
        keys = set(self._store._versions.keys()) | set(self._writes.keys())
        out: list[tuple[str, str]] = []
        for key in sorted(keys):
            if not key.startswith(prefix):
                continue
            if key in self._writes:
                val = self._writes[key]
            else:
                val = self._store._read_at(key, self._snapshot_ts)
            if val is not _DELETED:
                out.append((key, val))
        return out

    def commit(self) -> bool:
        self._ensure_active()
        ok = self._store._commit(self)
        if ok:
            self._state = "committed"
        else:
            self._state = "rolled_back"
            self._writes.clear()
        return ok

    def rollback(self) -> None:
        if self._state == "active":
            self._writes.clear()
            self._state = "rolled_back"
        # idempotent no-op when already finished
