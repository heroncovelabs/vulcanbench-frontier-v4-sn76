import pytest

from more_itertools import interleave_evenly


def test_empty_list():
    assert list(interleave_evenly([])) == []


def test_empty_tuple_and_iterator_type():
    result = interleave_evenly(())
    assert iter(result) is result
    assert list(result) == []


def test_empty_with_empty_lengths():
    assert list(interleave_evenly([], lengths=[])) == []


def test_empty_with_mismatched_lengths():
    with pytest.raises(ValueError):
        list(interleave_evenly([], lengths=[1]))


def test_unsized_without_lengths_still_errors():
    with pytest.raises(ValueError):
        list(interleave_evenly([iter([1])]))


def test_non_empty_unchanged():
    assert list(interleave_evenly([[1, 2, 3, 4, 5], ['a', 'b']])) == [
        1, 2, 'a', 3, 4, 'b', 5,
    ]
    assert list(interleave_evenly([[1, 2, 3], [4, 5], [6, 7, 8]])) == [
        1, 6, 4, 2, 7, 3, 8, 5,
    ]


def test_single_and_empty_members():
    assert list(interleave_evenly([[1, 2, 3]])) == [1, 2, 3]
    assert list(interleave_evenly([[], []])) == []
    assert list(interleave_evenly([[], [1]])) == [1]
