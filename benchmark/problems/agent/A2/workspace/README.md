# Log cleaning task

`data/` contains event logs in `*.jsonl` shards and one `legacy.csv` file. Some lines/rows
are malformed, some records are invalid, and some `event_id`s appear more than once with
different timestamps/revisions.

Write and run Python code in this workspace to produce:

- `output/summary.json`
- `output/clean_events.jsonl`

Follow the exact specification in the task prompt. Do not modify files under `data/`.
