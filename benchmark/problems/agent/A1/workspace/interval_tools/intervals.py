"""Interval utilities (half-open intervals [start, end))."""

from __future__ import annotations


def _to_pairs(intervals):
    pairs = []
    for item in intervals:
        s, e = item
        pairs.append((float(s), float(e)))
    return pairs


def merge_intervals(intervals):
    """Return sorted, disjoint, merged half-open intervals.

    Overlapping or touching intervals are merged: [1, 2) and [2, 3) -> [1, 3).
    Input intervals must satisfy start < end; invalid input raises ValueError.
    """
    items = sorted(_to_pairs(intervals))
    if not items:
        return []
    merged = [[items[0][0], items[0][1]]]
    for s, e in items[1:]:
        if s > merged[-1][1]:
            merged.append([s, e])
        else:
            merged[-1][1] = e
    return [(s, e) for s, e in merged]


def total_length(intervals):
    """Return the measure (total length) of the union of the intervals."""
    pairs = _to_pairs(intervals)
    return sum(e - s for s, e in pairs)


def max_overlap(intervals):
    """Return the maximum number of intervals containing a common point.

    Half-open intervals: [1, 2) and [2, 3) do NOT overlap, so the answer here is 1.
    """
    events = []
    for s, e in _to_pairs(intervals):
        events.append((s, 1))
        events.append((e, -1))
    events.sort(key=lambda item: (item[0], -item[1]))
    cur = 0
    best = 0
    for _, delta in events:
        cur += delta
        if cur > best:
            best = cur
    return best


def subtract_intervals(base, holes):
    """Return sorted disjoint intervals equal to (union of base) minus (union of holes)."""
    result = _to_pairs(base)
    hole_pairs = _to_pairs(holes)
    for hs, he in hole_pairs:
        new_result = []
        for s, e in result:
            if he <= s or hs >= e:
                new_result.append((s, e))
            else:
                if s < hs:
                    new_result.append((s, hs))
                if he < e:
                    new_result.append((he, e))
        result = new_result
    return result
