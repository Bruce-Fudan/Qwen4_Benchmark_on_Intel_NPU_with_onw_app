```python
cat > interval_tools/intervals.py << 'EOF'
"""Interval utilities (half-open intervals [start, end))."""

from __future__ import annotations

import numbers
from collections.abc import Iterable


def _validate_point(value):
    if isinstance(value, bool) or not isinstance(value, (int, float, numbers.Real)):
        raise ValueError(f"interval endpoints must be real numbers, got {value!r}")
    return value


def _to_pairs(intervals):
    """Validate ``intervals`` and return a list of (start, end) numeric pairs."""
    if intervals is None or isinstance(intervals, (str, bytes)) or not isinstance(intervals, Iterable):
        raise ValueError("intervals must be an iterable of (start, end) pairs")

    pairs = []
    for item in intervals:
        if isinstance(item, (str, bytes)) or not isinstance(item, Iterable):
            raise ValueError(f"each interval must be a (start, end) pair, got {item!r}")
        try:
            start, end = item
        except TypeError:
            raise ValueError(f"each interval must be a (start, end) pair, got {item!r}") from None
        except ValueError:
            raise ValueError(f"each interval must have exactly 2 endpoints, got {item!r}") from None

        start = _validate_point(start)
        end = _validate_point(end)
        if not (start < end):
            raise ValueError(f"interval end must be greater than start, got {(start, end)!r}")
        pairs.append((start, end))
    return pairs


def merge_intervals(intervals):
    """Return sorted, disjoint, merged half-open intervals.

    Overlapping or touching intervals are merged: [1, 2) and [2, 3) -> [1, 3).
    Input intervals must satisfy start < end; invalid input raises ValueError.
    """
    items = sorted(_to_pairs(intervals))
    merged: list = []
    for start, end in items:
        if merged and start <= merged[-1][1]:
            if end > merged[-1][1]:
                merged[-1][1] = end
        else:
            merged.append([start, end])
    return [(s, e) for s, e in merged]


def total_length(intervals):
    """Return the measure (total length) of the union of the intervals."""
    return sum(e - s for s, e in merge_intervals(intervals))


def max_overlap(intervals):
    """Return the maximum number of intervals containing a common point.

    Half-open intervals: [1, 2) and [2, 3) do NOT overlap, so the answer here is 1.
    At an identical coordinate, closes are processed before opens.
    """
    events = []
    for s, e in _to_pairs(intervals):
        events.append((s, 1))
        events.append((e, -1))
    events.sort(key=lambda item: (item[0], item[1]))

    cur = 0
    best = 0
    for _, delta in events:
        cur += delta
        if cur > best:
            best = cur
    return best


def subtract_intervals(base, holes):
    """Return sorted disjoint intervals equal to (union of base) minus (union of holes)."""
    base_merged = merge_intervals(base)
    if not base_merged:
        return []
    holes_merged = merge_intervals(holes)
    if not holes_merged:
        return [(s, e) for s, e in base_merged]

    result: list = []
    hi = 0
    for s, e in base_merged:
        while hi < len(holes_merged) and holes_merged[hi][1] <= s:
            hi += 1
        cur = s
        idx = hi
        while idx < len(holes_merged) and holes_merged[idx][0] < e:
            hs, he = holes_merged[idx]
            if hs > cur:
                result.append((cur, hs))
            cur = max(cur, he)
            idx += 1
            if cur >= e:
                break
        if cur < e:
            result.append((cur, e))
    return result
EOF
python -m pytest -q 2>&1 | tail -30
</parameter>
</div>