"""Fixed reference implementation of interval_tools.intervals."""

from __future__ import annotations


def _is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _to_pairs(intervals):
    if intervals is None:
        raise ValueError("intervals must be iterable")
    pairs = []
    try:
        iterator = iter(intervals)
    except TypeError as exc:
        raise ValueError("intervals must be iterable") from exc
    for item in iterator:
        try:
            s, e = item
        except (TypeError, ValueError) as exc:
            raise ValueError("each interval must be a pair (start, end)") from exc
        if not _is_num(s) or not _is_num(e):
            raise ValueError("interval endpoints must be numeric")
        if not (s < e):
            raise ValueError("interval must satisfy start < end")
        pairs.append((s, e))
    return pairs


def merge_intervals(intervals):
    items = sorted(_to_pairs(intervals), key=lambda p: (p[0], p[1]))
    if not items:
        return []
    merged = [list(items[0])]
    for s, e in items[1:]:
        if s > merged[-1][1]:
            merged.append([s, e])
        else:
            if e > merged[-1][1]:
                merged[-1][1] = e
    return [(s, e) for s, e in merged]


def total_length(intervals):
    return sum(e - s for s, e in merge_intervals(intervals))


def max_overlap(intervals):
    pairs = _to_pairs(intervals)
    events = []
    for s, e in pairs:
        events.append((s, 1))
        events.append((e, -1))
    # At equal coordinates, process ends (-1) before starts (+1): half-open intervals
    events.sort(key=lambda item: (item[0], item[1]))
    cur = 0
    best = 0
    for _, delta in events:
        cur += delta
        if cur > best:
            best = cur
    return best


def subtract_intervals(base, holes):
    base_merged = merge_intervals(base)
    holes_merged = merge_intervals(holes)
    result = base_merged
    for hs, he in holes_merged:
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
    return merge_intervals(result)
