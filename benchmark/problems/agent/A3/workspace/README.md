# todo CLI

Run from this directory:

- `python todo.py add <text...>` — prints `added <id>`
- `python todo.py list` — prints `empty` or lines `<id> [ ] <text>` / `<id> [x] <text>`
- `python todo.py done <id>` — prints `done <id>`
- `python todo.py remove <id>` — prints `removed <id>`

State is stored in `tasks.json` in the current working directory.
