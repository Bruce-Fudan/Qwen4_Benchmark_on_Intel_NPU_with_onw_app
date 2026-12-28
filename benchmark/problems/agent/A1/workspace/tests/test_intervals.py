import pytest

from interval_tools import (
    max_overlap,
    merge_intervals,
    subtract_intervals,
    total_length,
)


def test_merge_overlapping():
    assert merge_intervals([(5, 8), (1, 4), (2, 3)]) == [(1, 4), (5, 8)]


def test_merge_touching():
    assert merge_intervals([(1, 2), (2, 3), (5, 6), (5, 6)]) == [(1, 3), (5, 6)]


def test_merge_nested_keeps_larger_end():
    assert merge_intervals([(1, 10), (2, 3), (4, 5)]) == [(1, 10)]


def test_merge_validation():
    with pytest.raises(ValueError):
        merge_intervals([(3, 3)])
    with pytest.raises(ValueError):
        merge_intervals([(4, 2)])


def test_total_length_overlaps():
    assert total_length([(0, 5), (2, 7), (10, 11)]) == 8


def test_total_length_touching():
    assert total_length([(0, 1), (1, 2), (2, 3)]) == 3


def test_max_overlap_basic():
    assert max_overlap([(0, 3), (1, 4), (2, 5)]) == 3


def test_max_overlap_touching_not_overlap():
    assert max_overlap([(1, 2), (2, 3), (3, 4)]) == 1
    assert max_overlap([(0, 5), (1, 2), (4, 6)]) == 2


def test_subtract_simple():
    assert subtract_intervals([(0, 10)], [(2, 3), (5, 6)]) == [(0, 2), (3, 5), (6, 10)]


def test_subtract_unnormalized_inputs():
    assert subtract_intervals([(0, 5), (3, 8)], [(1, 2)]) == [(0, 1), (2, 8)]
    assert subtract_intervals([(0, 20)], [(5, 6), (4, 10), (3, 5)]) == [(0, 3), (10, 20)]
    assert subtract_intervals([(0, 5)], [(5, 8)]) == [(0, 5)]
