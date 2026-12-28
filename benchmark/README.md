# Benchmark materials and runner

- `problems/` — the 14 question groups, including prompts, rubrics, reference solutions, hidden tests, starter workspaces, and self-check records. See `problems/manifest.json`.
- `harness/` — the offline runner and tooling:
  - `build_specs.py` builds `run_specs.json` from the problem files with natural-user prompt wording and leak checks.
  - `daemon.py` / `supervisor.py` run all 19 runs sequentially with isolated contexts, streaming capture, watchdogs, health waits/retries, and safe tool loops.
  - `safety.py` performs AST syntax/safety checks; `sandbox.py` executes code in a bwrap-isolated sandbox.
  - `production_config.json` records the timeout/turn/context limits used.
  - `mock_server.py` + local mock configuration were used for pre-run fault injection (not part of the final results).
- `scripts/` — answer-key verification scripts (`check_values.py`, `verify_symbolic.py`).

The public package does not include failed attempts, abandoned runs, or backups. See the top-level `README.md` / `README.en.md` and `reports/` for the experiment overview.
