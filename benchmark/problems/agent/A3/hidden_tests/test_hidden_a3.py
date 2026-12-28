import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path.cwd()


def make_tmp():
    d = tempfile.TemporaryDirectory(dir=str(ROOT))
    p = Path(d.name)
    shutil.copy(ROOT / "todo.py", p / "todo.py")
    return d, p


def run(p, *args):
    return subprocess.run(
        [sys.executable, str(p / "todo.py"), *args],
        cwd=str(p),
        text=True,
        capture_output=True,
    )


def test_basic_commands_and_state(tmp_path=None):
    d, p = make_tmp()
    try:
        r = run(p, "list")
        assert r.returncode == 0 and r.stdout.strip() == "empty"
        r = run(p, "add", "buy", "milk")
        assert r.returncode == 0 and r.stdout.strip() == "added 1"
        r = run(p, "add", "write report")
        assert r.stdout.strip() == "added 2"
        r = run(p, "list")
        assert r.stdout.splitlines() == ["1 [ ] buy milk", "2 [ ] write report"]
        r = run(p, "done", "1")
        assert r.returncode == 0 and r.stdout.strip() == "done 1"
        r = run(p, "list")
        assert r.stdout.splitlines() == ["1 [x] buy milk", "2 [ ] write report"]
        r = run(p, "remove", "2")
        assert r.returncode == 0 and r.stdout.strip() == "removed 2"
        r = run(p, "list")
        assert r.stdout.splitlines() == ["1 [x] buy milk"]
        state = json.loads((p / "tasks.json").read_text(encoding="utf-8"))
        assert state["next_id"] == 3
        assert state["tasks"] == [{"id": 1, "text": "buy milk", "done": True}]
        assert not (p / "tasks.json.tmp").exists()
    finally:
        d.cleanup()


def test_undo_redo_add_and_list():
    d, p = make_tmp()
    try:
        assert run(p, "add", "one").stdout.strip() == "added 1"
        assert run(p, "add", "two").stdout.strip() == "added 2"
        r = run(p, "undo")
        assert r.returncode == 0 and r.stdout.strip() == "undone"
        assert run(p, "list").stdout.splitlines() == ["1 [ ] one"]
        r = run(p, "undo")
        assert r.returncode == 0 and r.stdout.strip() == "undone"
        assert run(p, "list").stdout.strip() == "empty"
        r = run(p, "redo")
        assert r.returncode == 0 and r.stdout.strip() == "redone"
        assert run(p, "list").stdout.splitlines() == ["1 [ ] one"]
        r = run(p, "redo")
        assert r.returncode == 0 and r.stdout.strip() == "redone"
        assert run(p, "list").stdout.splitlines() == ["1 [ ] one", "2 [ ] two"]
        r = run(p, "redo")
        assert r.returncode == 2 and "nothing to redo" in r.stderr
    finally:
        d.cleanup()


def test_new_mutation_clears_redo_and_reuses_id():
    d, p = make_tmp()
    try:
        run(p, "add", "one")
        run(p, "undo")
        r = run(p, "add", "new")
        assert r.stdout.strip() == "added 1"
        r = run(p, "redo")
        assert r.returncode == 2 and "nothing to redo" in r.stderr
        assert run(p, "list").stdout.splitlines() == ["1 [ ] new"]
    finally:
        d.cleanup()


def test_undo_redo_done_and_remove():
    d, p = make_tmp()
    try:
        run(p, "add", "one")
        run(p, "add", "two")
        run(p, "done", "1")
        run(p, "remove", "2")
        assert run(p, "list").stdout.splitlines() == ["1 [x] one"]
        assert run(p, "undo").stdout.strip() == "undone"  # undo remove
        assert run(p, "list").stdout.splitlines() == ["1 [x] one", "2 [ ] two"]
        assert run(p, "undo").stdout.strip() == "undone"  # undo done
        assert run(p, "list").stdout.splitlines() == ["1 [ ] one", "2 [ ] two"]
        assert run(p, "redo").stdout.strip() == "redone"  # redo done
        assert run(p, "list").stdout.splitlines() == ["1 [x] one", "2 [ ] two"]
        assert run(p, "redo").stdout.strip() == "redone"  # redo remove
        assert run(p, "list").stdout.splitlines() == ["1 [x] one"]
        state = json.loads((p / "tasks.json").read_text(encoding="utf-8"))
        assert [t["id"] for t in state["tasks"]] == [1]
    finally:
        d.cleanup()


def test_nothing_to_undo_fresh_and_history_persists_across_processes():
    d, p = make_tmp()
    try:
        r = run(p, "undo")
        assert r.returncode == 2 and "nothing to undo" in r.stderr
        assert not (p / "tasks.json").exists()
        run(p, "add", "persist")
        # separate process for each command already; check history survived
        run(p, "add", "second")
        assert run(p, "undo").stdout.strip() == "undone"
        assert run(p, "list").stdout.splitlines() == ["1 [ ] persist"]
        run(p, "redo")
        assert run(p, "list").stdout.splitlines() == ["1 [ ] persist", "2 [ ] second"]
    finally:
        d.cleanup()


def test_failed_command_does_not_consume_history_and_errors():
    d, p = make_tmp()
    try:
        run(p, "add", "one")
        before = (p / "tasks.json").read_text(encoding="utf-8")
        bad_cases = [
            ["add"],
            ["done"],
            ["done", "abc"],
            ["done", "99"],
            ["done", "1", "2"],
            ["remove", "99"],
            ["remove", "abc"],
            ["list", "extra"],
            ["undo", "extra"],
            ["redo", "extra"],
            ["unknown"],
        ]
        for args in bad_cases:
            r = run(p, *args)
            assert r.returncode == 2, args
        # state unchanged by failed commands
        assert (p / "tasks.json").read_text(encoding="utf-8") == before
        # history still available
        assert run(p, "undo").stdout.strip() == "undone"
        assert run(p, "list").stdout.strip() == "empty"
    finally:
        d.cleanup()


def test_done_already_done_is_noop_for_history():
    d, p = make_tmp()
    try:
        run(p, "add", "one")
        run(p, "done", "1")
        run(p, "done", "1")
        assert run(p, "undo").stdout.strip() == "undone"
        # second done should not have consumed an undo entry: this undo reverts done
        assert run(p, "list").stdout.splitlines() == ["1 [ ] one"]
        assert run(p, "undo").stdout.strip() == "undone"
        assert run(p, "list").stdout.strip() == "empty"
    finally:
        d.cleanup()


def test_undo_remove_restores_id_and_next_id():
    d, p = make_tmp()
    try:
        run(p, "add", "one")
        run(p, "add", "two")
        run(p, "remove", "2")
        assert run(p, "undo").stdout.strip() == "undone"
        assert run(p, "list").stdout.splitlines() == ["1 [ ] one", "2 [ ] two"]
        # next id remains 3 after restoring removed id 2
        assert run(p, "add", "three").stdout.strip() == "added 3"
        assert run(p, "list").stdout.splitlines() == ["1 [ ] one", "2 [ ] two", "3 [ ] three"]
    finally:
        d.cleanup()


def test_undo_add_restores_next_id_reuse():
    d, p = make_tmp()
    try:
        run(p, "add", "one")
        run(p, "add", "two")
        run(p, "remove", "1")
        run(p, "undo")  # restore 1
        run(p, "undo")  # undo add 2 -> next_id should be 2
        assert run(p, "list").stdout.splitlines() == ["1 [ ] one"]
        assert run(p, "add", "replacement").stdout.strip() == "added 2"
        assert run(p, "list").stdout.splitlines() == ["1 [ ] one", "2 [ ] replacement"]
    finally:
        d.cleanup()


def test_legacy_state_without_history_keys_is_supported():
    d, p = make_tmp()
    try:
        (p / "tasks.json").write_text(
            json.dumps({"next_id": 3, "tasks": [{"id": 1, "text": "old", "done": False}]}),
            encoding="utf-8",
        )
        assert run(p, "list").stdout.splitlines() == ["1 [ ] old"]
        assert run(p, "add", "new").stdout.strip() == "added 3"
        assert run(p, "undo").stdout.strip() == "undone"
        assert run(p, "list").stdout.splitlines() == ["1 [ ] old"]
    finally:
        d.cleanup()


def test_no_temp_file_left_and_valid_json_after_each_command():
    d, p = make_tmp()
    try:
        cmds = [["add", "a"], ["add", "b"], ["done", "1"], ["undo"], ["redo"], ["remove", "2"], ["undo"]]
        for args in cmds:
            r = run(p, *args)
            assert r.returncode == 0, (args, r.stderr)
            assert (p / "tasks.json").exists()
            json.loads((p / "tasks.json").read_text(encoding="utf-8"))
            assert not (p / "tasks.json.tmp").exists()
    finally:
        d.cleanup()
