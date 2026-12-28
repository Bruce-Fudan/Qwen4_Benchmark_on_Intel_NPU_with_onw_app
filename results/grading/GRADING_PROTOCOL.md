# Grading instructions for subagents (offline only)

Root: `/workspace`

Read first:
- `README2.md` (grading guide)
- `README.md` top section for special notes: C2 final = `attempt_02` (attempt_01 was OOM); A2/A3 final `attempt_01` completed after user-authorized temporary safety whitelist resume; `safety.py` restored. Grade only final successful artifacts; ignore all failed attempts/backups.
- The relevant `problems/<category>/<QID>.md` (prompt, rubric, reference answer).
- For code/agent: reference solution and hidden tests in `problems/...`.

Hard constraints:
- No model API calls, no benchmark reruns, no modifications to `.qwen4_bench/runs/`, `.qwen4_bench/problems/`, or onw.
- Hidden tests must run ONLY in fresh temporary copies under `/tmp/qwen4_grade_<QID>/` using `/workspace/.qwen4_bench/venv/bin/python -m pytest`.
- Do not modify original results. Only write your own grading files:
  - `/workspace/.qwen4_bench/grading/<QID>.md`
  - `/workspace/.qwen4_bench/grading/<QID>.json`

Where final artifacts are:
- `runs/<run_id>/final.json` gives `status`, `attempts`, `last_attempt_dir`.
- Use `last_attempt_dir` for that run. (C2 -> `attempts/attempt_02`; A2/A3 -> final `attempt_01` after resume.)
- Math/Physics & science: `attempt_dir/final_answer.md`, plus `api/content_*.txt`, `api/reasoning_*.txt` if needed, `tool_calls/` for tool runs.
- Coding: final `attempt_dir/sandbox/solution.py`; history in `tool_calls/`.
- Agent: final `attempt_dir/sandbox/` workspace.

Grading rules:
1. Math/Physics/Science (MP1-MP5, S1-S3):
   - Grade each run (`pure` and `tool` separately for MP; one run for S) strictly against the rubric in the problem `.md` and reference answer.
   - Award itemized partial credit per rubric item; verify numerical answers against reference/tolerances; check derivations/reasoning quality and missing/incorrect steps.
   - Tool setting: may use tool outputs; do not penalize legitimate tool use, but verify final answer.
   - Score 0-100 per run; note if non-completed status.
2. Coding (C1-C3):
   - Copy final `solution.py` to a fresh temp dir; copy the hidden test file (`problems/coding/Cx/tests/test_cx.py`) there as needed; run pytest with the venv python from that temp cwd.
   - Record total passed/failed, failed test names, failure traceback excerpt, pytest summary.
   - Score = (passed/total)*100 per rubric (all pass = 100); if final sandbox/solution.py missing or import fails, record 0 with reason; mention smoke/earlier submissions only as context.
3. Agent (A1-A3):
   - Copy final `attempt_dir/sandbox/` to a fresh temp dir; run hidden test(s) from `problems/agent/Ax/hidden_tests/` with cwd = temp copy, using venv python. A2 hidden test expects cwd containing `data/`, `output/`; A3 hidden test invokes `todo.py` via subprocess; A1 hidden test needs cwd containing `interval_tools/` (PYTHONPATH=. or cwd temp).
   - Record total passed/failed, names, tracebacks, summary; also check task-specific artifacts (A2 output files, data unchanged; A3 final todo.py).
   - Score = (passed/total)*100 (all pass = 100) per rubric; note any special caveats from README (A2/A3 resumed after whitelist) but grade final artifacts.
4. If run status is not `completed`, use rubric/README2 rule (usually 0 or partial) and explain; do not silently ignore.

Output JSON format (`<QID>.json`):
```json
{
  "qid": "MP1",
  "category": "math_physics",
  "runs": [
    {
      "run_id": "MP1_pure",
      "status": "completed",
      "score": 0.0,
      "criteria": [{"item": "...", "points": 0, "max": 0, "note": "..."}],
      "hidden_tests": null,
      "summary": "one-paragraph justification"
    }
  ],
  "notes": "optional caveats"
}
```
For coding/agent, `hidden_tests`: `{"passed": N, "total": M, "failed": ["test_name", ...], "pytest_summary": "..."}`. `score` numeric 0-100 (one decimal allowed).

Output Markdown (`<QID>.md`): human-readable detailed grading ledger for each run with:
- run_id, status, final artifact path, score
- itemized points (rubric criterion → awarded/max, evidence)
- key correct points / errors / omissions (quote short snippets or file/line references)
- hidden test results and failure excerpts if applicable
- deduction rationale and final comment
Be rigorous and evidence-based; no grade inflation; if answer is truncated/missing, score accordingly. Final response to parent: concise summary with run scores and file paths written.
