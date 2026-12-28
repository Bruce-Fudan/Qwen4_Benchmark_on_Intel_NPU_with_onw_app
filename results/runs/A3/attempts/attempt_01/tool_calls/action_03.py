import os

CONTENT = r'''#!/usr/bin/env python3
"""A tiny persistent todo CLI.

Usage:
    python todo.py add <text...>
    python todo.py list
    python todo.py done <id>
    python todo.py remove <id>
    python todo.py undo
    python todo.py redo

State is stored in ./tasks.json in the current working directory.
Writes are atomic: a temp file in the same directory is written first and
then atomically renamed onto tasks.json.
"""

from __future__ import annotations

import copy
import json
import os
import sys

STATE_FILE = "tasks.json"


def load_state():
    state = {"next_id": 1, "tasks": []}
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as fh:
            loaded = json.load(fh)
        if isinstance(loaded, dict):
            for key, value in loaded.items():
                state[key] = value
    if not isinstance(state.get("tasks"), list):
        state["tasks"] = []
    if not isinstance(state.get("next_id"), int):
        state["next_id"] = 1
    if not isinstance(state.get("undo_stack"), list):
        state["undo_stack"] = []
    if not isinstance(state.get("redo_stack"), list):
        state["redo_stack"] = []
    return state


def save_state(state):
    state["tasks"] = state.get("tasks", [])
    state["next_id"] = state.get("next_id", 1)
    state["undo_stack"] = state.get("undo_stack", [])
    state["redo_stack"] = state.get("redo_stack", [])
    directory = os.path.dirname(os.path.abspath(STATE_FILE))
    tmp_path = os.path.join(directory, os.path.basename(STATE_FILE) + ".tmp")
    with open(tmp_path, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2, sort_keys=True)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp_path, STATE_FILE)


def parse_id(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def take_snapshot(state):
    return {
        "tasks": copy.dee[host]opy(state.get("tasks", [])),
        "next_id": state.get("next_id", 1),
    }


def apply_snapshot(state, snapshot):
    state["tasks"] = copy.dee[host]opy(snapshot.get("tasks", []))
    state["next_id"] = snapshot.get("next_id", 1)


def mutate(state, func):
    """Run a state-changing callback; on success record undo history."""
    result = func(state)
    if not result:
        return None
    state["undo_stack"].append(take_snapshot(state_before[0]))
    state["redo_stack"] = []
    save_state(state)
    return result


def cmd_add(args):
    if not args:
        print("error: add requires text", file=sys.stderr)
        return 2
    text = " ".join(args)
    state = load_state()
    before = take_snapshot(state)
    tid = int(state.get("next_id", 1))
    state.setdefault("tasks", []).append({"id": tid, "text": text, "done": False})
    state["next_id"] = tid + 1
    state["undo_stack"].append(before)
    state["redo_stack"] = []
    save_state(state)
    print(f"added {tid}")
    return 0


def cmd_list(args):
    if args:
        print("error: list takes no arguments", file=sys.stderr)
        return 2
    state = load_state()
    tasks = sorted(state.get("tasks", []), key=lambda t: t["id"])
    if not tasks:
        print("empty")
        return 0
    for task in tasks:
        mark = "x" if task.get("done") else " "
        print(f"{task['id']} [{mark}] {task['text']}")
    return 0


def cmd_done(args):
    if len(args) != 1:
        print("error: done requires exactly one id", file=sys.stderr)
        return 2
    tid = parse_id(args[0])
    if tid is None:
        print("error: invalid id", file=sys.stderr)
        return 2
    state = load_state()
    before = take_snapshot(state)
    for task in state.get("tasks", []):
        if task["id"] == tid:
            if task.get("done"):
                print(f"done {tid}")
                return 0
            task["done"] = True
            state["undo_stack"].append(before)
            state["redo_stack"] = []
            save_state(state)
            print(f"done {tid}")
            return 0
    print("error: task not found", file=sys.stderr)
    return 2


def cmd_remove(args):
    if len(args) != 1:
        print("error: remove requires exactly one id", file=sys.stderr)
        return 2
    tid = parse_id(args[0])
    if tid is None:
        print("error: invalid id", file=sys.stderr)
        return 2
    state = load_state()
    before = take_snapshot(state)
    tasks = state.get("tasks", [])
    for idx, task in enumerate(tasks):
        if task["id"] == tid:
            del tasks[idx]
            state["undo_stack"].append(before)
            state["redo_stack"] = []
            save_state(state)
            print(f"removed {tid}")
            return 0
    print("error: task not found", file=sys.stderr)
    return 2


def cmd_undo(args):
    if args:
        print("error: undo takes no arguments", file=sys.stderr)
        return 2
    state = load_state()
    if not state["undo_stack"]:
        print("error: nothing to undo", file=sys.stderr)
        return 2
    snapshot = state["undo_stack"].pop()
    state["redo_stack"].append(take_snapshot(state))
    apply_snapshot(state, snapshot)
    save_state(state)
    print("undone")
    return 0


def cmd_redo(args):
    if args:
        print("error: redo takes no arguments", file=sys.stderr)
        return 2
    state = load_state()
    if not state["redo_stack"]:
        print("error: nothing to redo", file=sys.stderr)
        return 2
    snapshot = state["redo_stack"].pop()
    state["undo_stack"].append(take_snapshot(state))
    apply_snapshot(state, snapshot)
    save_state(state)
    print("redone")
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print("error: missing command", file=sys.stderr)
        return 2
    cmd, args = argv[0], argv[1:]
    if cmd == "add":
        return cmd_add(args)
    if cmd == "list":
        return cmd_list(args)
    if cmd == "done":
        return cmd_done(args)
    if cmd == "remove":
        return cmd_remove(args)
    if cmd == "undo":
        return cmd_undo(args)
    if cmd == "redo":
        return cmd_redo(args)
    print(f"error: unknown command {cmd}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
'''

with open('todo.py', 'w', encoding='utf-8') as fh:
    fh.write(CONTENT)
print("written", len(CONTENT))
