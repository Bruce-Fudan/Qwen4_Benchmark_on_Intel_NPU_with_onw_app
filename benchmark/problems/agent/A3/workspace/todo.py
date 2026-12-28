#!/usr/bin/env python3
"""A tiny persistent todo CLI.

Usage:
    python todo.py add <text...>
    python todo.py list
    python todo.py done <id>
    python todo.py remove <id>

State is stored in ./tasks.json in the current working directory.
"""

from __future__ import annotations

import json
import os
import sys

STATE_FILE = "tasks.json"


def load_state():
    if not os.path.exists(STATE_FILE):
        return {"next_id": 1, "tasks": []}
    with open(STATE_FILE, "r", encoding="utf-8") as fh:
        return json.load(fh)


def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2, sort_keys=True)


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
    tid = int(state.get("next_id", 1))
    state.setdefault("tasks", []).append({"id": tid, "text": text, "done": False})
    state["next_id"] = tid + 1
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
    for task in state.get("tasks", []):
        if task["id"] == tid:
            task["done"] = True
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
    tasks = state.get("tasks", [])
    for idx, task in enumerate(tasks):
        if task["id"] == tid:
            del tasks[idx]
            save_state(state)
            print(f"removed {tid}")
            return 0
    print("error: task not found", file=sys.stderr)
    return 2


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
    print(f"error: unknown command {cmd}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
