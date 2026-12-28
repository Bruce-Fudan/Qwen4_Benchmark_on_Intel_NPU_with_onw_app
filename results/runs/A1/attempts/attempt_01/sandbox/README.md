# interval_tools

Small utility package for half-open intervals `[start, end)`.

Public API (see `interval_tools/intervals.py` for docstrings):

- `merge_intervals(intervals)`
- `total_length(intervals)`
- `max_overlap(intervals)`
- `subtract_intervals(base, holes)`

Run tests with pytest from the project root, e.g. by executing Python code:

```python
import pytest
raise SystemExit(pytest.main(["-q"]))
```

Known failing tests are in `tests/test_intervals.py`.
