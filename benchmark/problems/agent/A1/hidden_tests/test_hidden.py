import pytest

from interval_tools import (
    max_overlap,
    merge_intervals,
    subtract_intervals,
    total_length,
)


def test_merge_edges_empty_single_negative_float():
    assert merge_intervals([]) == []
    assert merge_intervals([(-3.5, -1.25)]) == [(-3.5, -1.25)]
    assert merge_intervals([(2, 5), (-4, -1), (5, 7), (5, 5.5)]) == [(-4, -1), (2, 7)]


def test_merge_contained_reverse_and_duplicates():
    assert merge_intervals([(0, 100), (10, 20), (30, 40), (0, 100)]) == [(0, 100)]
    assert merge_intervals([(3, 5), (5, 5.5), (4, 4.5), (5.5, 6)]) == [(3, 6)]


def test_merge_invalid_inputs():
    for bad in (
        [(1, 2), (3, 3)],
        [(1, 2), (5, 4)],
        [(1, 2), (3,)],
        [(1, 2), (3, 4, 5)],
        [(1, "a")],
        [(True, 2)],
        [(None, 2)],
        None,
        5,
        [(1, 2), "bad"],
    ):
        with pytest.raises(ValueError):
            merge_intervals(bad)


def test_total_length_edges():
    assert total_length([]) == 0
    assert total_length([(0, 5), (2, 7), (10, 11)]) == 8
    assert total_length([(5, 5.5), (0, 5), (0, 5)]) == 5.5
    assert total_length([(-5, -2), (-6, -4), (10, 12)]) == 6


def test_exact_type_not_float_required_but_values_equal():
    assert merge_intervals([(1, 3), (2, 4)]) == [(1, 4)]
    assert total_length([(1, 3), (2, 4)]) == 3


def test_max_overlap_edges():
    assert max_overlap([]) == 0
    assert max_overlap([(1, 2), (2, 3), (3, 4)]) == 1
    assert max_overlap([(1, 2), (2, 3), (1, 3)]) == 2
    assert max_overlap([(1, 4), (2, 5), (5, 6), (1, 4)]) == 3
    assert max_overlap([(0, 10), (0, 10), (5, 5.5)]) == 3
    assert max_overlap([(-5, 0), (-1, 1), (0, 2)]) == 2
    assert max_overlap([(1, 2), (1, 2)]) == 2


def test_max_overlap_validation():
    with pytest.raises(ValueError):
        max_overlap([(1, 1)])
    with pytest.raises(ValueError):
        max_overlap([(2, 1)])


def test_subtract_empty_and_basic():
    assert subtract_intervals([], [(1, 2)]) == []
    assert subtract_intervals([(1, 5)], []) == [(1, 5)]
    assert subtract_intervals([(1, 5)], [(1, 5)]) == []
    assert subtract_intervals([(1, 5)], [(-10, 10)]) == []
    assert subtract_intervals([(1, 5)], [(10, 20)]) == [(1, 5)]


def test_subtract_touching_and_nested_holes():
    assert subtract_intervals([(0, 10)], [(0, 2), (8, 10)]) == [(2, 8)]
    assert subtract_intervals([(0, 10)], [(9, 20), (-5, 1)]) == [(1, 9)]
    assert subtract_intervals([(0, 10)], [(3, 4), (2, 5), (7, 8)]) == [(0, 2), (5, 7), (8, 10)]


def test_subtract_multiple_bases_and_spanning_hole():
    base = [(0, 3), (5, 8), (10, 12), (2, 4)]
    holes = [(1, 6), (11, 20), (7, 8)]
    # union(base) = [0,4) U [5,8) U [10,12); holes hit [1,6) and [11,20) and [7,8)
    # [0,4)-[1,6) -> [0,1); [5,8)-[1,6)->[6,8), then -[7,8)->[6,7); [10,12)-[11,20)->[10,11)
    assert subtract_intervals(base, holes) == [(0, 1), (6, 7), (10, 11)]


def test_subtract_unnormalized_holes_touching_merge():
    assert subtract_intervals([(0, 10)], [(4, 5), (5, 6)]) == [(0, 4), (6, 10)]
    assert subtract_intervals([(0, 10), (10, 20)], [(19, 21), (-1, 1)]) == [(1, 19)]


def test_subtract_validation():
    with pytest.raises(ValueError):
        subtract_intervals([(0, 1)], [(2, 2)])
    with pytest.raises(ValueError):
        subtract_intervals([(2, 1)], [])
    with pytest.raises(ValueError):
        subtract_intervals([(0, 1)], [(0, 1), "x"])


def test_integration_random_like_small_examples():
    intervals = [(0, 5), (3, 8), (10, 11), (20, 25), (24, 26)]
    assert merge_intervals(intervals) == [(0, 8), (10, 11), (20, 26)]
    assert total_length(intervals) == 8 + 1 + 6
    assert max_overlap(intervals) == 2
    assert subtract_intervals(intervals, [(4, 21), (25, 30)]) == [(0, 4), (21, 25)]
