# Results layout

This directory contains the final successful evaluation results for `Qwen4-35B-A3B-nf4-onw`.

- `state.json` — clean index of the 19 runs (`status: all_done`), each pointing to its final successful attempt.
- `runs/<run_id>/final.json` — final run status and relative path to the graded attempt.
- `runs/<run_id>/attempts/<attempt>/` — final attempt artifacts:
  - `messages.json` — full conversation context for the run
  - `api/request_XX.json` — request payload (only `model`, `messages`, `stream: true`)
  - `api/stream_XX.jsonl` — raw SSE chunks with timestamps
  - `api/response_XX.json` — parsed content/reasoning/meta/usage
  - `api/content_XX.txt`, `api/reasoning_XX.txt` — extracted text
  - `tool_calls/` — submitted code/actions, raw execution results and feedback
  - `sandbox/` — final sandbox workspace (coding `solution.py`; agent final workspace)
  - `meta.json`, `final_answer.md`
- `grading/<QID>.md` and `grading/<QID>.json` — per-question grading ledgers (itemized rubric points, evidence, hidden-test results, deductions).
- `grading/SUMMARY.md` / `grading/SUMMARY.json` — score summary.
- `grading/GRADING_PROTOCOL.md` — offline grading instructions used for the 14 parallel grading subagents.

Only the final successful attempt of each run is included. Failed attempts, abandoned runs, backups, and dangerous-code audit copies are not part of this public results directory. Paths are anonymized (`/workspace`, `[home]`).

Special notes:
- `C2` final result is `attempts/attempt_02`.
- `A1` original `sandbox/` was not modified by the agent (the model put a shell heredoc fix in its final text instead of a Python tool action); the grading ledger awards 100 for the correctness of that fix (verified in a temporary copy: visible 10/10, hidden 13/13) and records the tool-protocol note.
- `A2` and `A3` final results are `attempts/attempt_01` (completed after a user-authorized controlled resume with a temporary safety-whitelist relaxation; original safety gate restored; see grading ledgers).
