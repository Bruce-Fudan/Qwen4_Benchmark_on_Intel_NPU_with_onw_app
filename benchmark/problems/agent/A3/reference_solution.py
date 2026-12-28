#!/usr/bin/env python3
"""Reference solution for A3: persistent todo CLI with undo/redo and atomic saves."""

from __future__ import annotations

import copy
import json
import os
import sys

STATE_FILE = "tasks.json"


def _empty_state():
    return {"next_id": 1, "tasks": [], "undo_stack": [], "redo_stack": []}


def load_state():
    if not os.path.exists(STATE_FILE):
        return _empty_state()
    with open(STATE_FILE, "r", encoding="utf-8") as fh:
        raw = json.load(fh)
    state = _empty_state()
    state["next_id"] = int(raw.get("next_id", 1))
    state["tasks"] = list(raw.get("tasks", []))
    state["undo_stack"] = list(raw.get("undo_stack", []))
    state["redo_stack"] = list(raw.get("redo_stack", []))
    return state


def save_state(state):
    tmp_path = STATE_FILE + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2, sort_keys=True)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp_path, STATE_FILE)


def _snapshot(state):
    return {"next_id": state["next_id"], "tasks": copy.dee[host]opy(state["tasks"])}


def _push_change(state, before):
    after = _snapshot(state)
    state["undo_stack"].append({"before": before, "after": after})
    state["redo_stack"] = []


def _restore(state, snap):
    state["next_id"] = snap["next_id"]
    state["tasks"] = copy.dee[host]opy(snap["tasks"])


def parse_id(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def cmd_add(args):
    if not args:
        print("error: add requires text", file=sys.stderr)
        return 2
    text = " ".join(args)
    state = load_state()
    before = _snapshot(state)
    tid = int(state["next_id"])
    state["tasks"].append({"id": tid, "text": text, "done": False})
    state["next_id"] = tid + 1
    _push_change(state, before)
    save_state(state)
    print(f"added {tid}")
    return 0


def cmd_list(args):
    if args:
        print("error: list takes no arguments", file=sys.stderr)
        return 2
    state = load_state()
    tasks = sorted(state["tasks"], key=lambda t: t["id"])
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
    for task in state["tasks"]:
        if task["id"] == tid:
            if not task.get("done"):
                before = _snapshot(state)
                task["done"] = True
                _push_change(state, before)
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
    for idx, task in enumerate(state["tasks"]):
        if task["id"] == tid:
            before = _snapshot(state)
            del state["tasks"][idx]
            _push_change(state, before)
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
    rec = state["undo_stack"].pop()
    _restore(state, rec["before"])
    state["redo_stack"].append(rec)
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
    rec = state["redo_stack"].pop()
    _restore(state, rec["after"])
    state["undo_stack"].append(rec)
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
