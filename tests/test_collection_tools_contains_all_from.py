"""Test for contains_all_from() in collection_tools.py."""

from copy import deepcopy

import pytest
from hypothesis import given
from hypothesis import strategies as st

from eepythontools.collection_tools import ExceededMaxNestingDepth, contains_all_from

values = st.recursive(
    st.none() | st.booleans() | st.integers() | st.floats() | st.text(),
    lambda children: st.lists(children, max_size=3)
    | st.dictionaries(st.text(), children, max_size=3),
    max_leaves=10,
)


@given(value=values, first_item_must_match=st.booleans())
def test_contains_a_copy_of_itself(value, first_item_must_match):
    assert contains_all_from(
        value, deepcopy(value), first_item_must_match, max_nesting_depth=100
    )


@pytest.mark.parametrize(
    "x, y",
    [
        ([1, 2], [2]),
        ({"a": 1, "b": 2}, {"a": 1}),
        ({"a": [1, 2]}, {"a": [1]}),
        ("abc", "abc"),
        (float("nan"), float("nan")),
        (10**400, 10**400),
    ],
)
def test_contains(x, y):
    assert contains_all_from(x, y)


@pytest.mark.parametrize(
    "x, y",
    [
        ([1], [1, 2]),
        ([1], [2]),
        ({"a": 1}, {"b": 1}),
        ({"a": 1}, {"a": 2}),
        ("abc", "a"),
        (1.0, float("nan")),
    ],
)
def test_does_not_contain(x, y):
    assert not contains_all_from(x, y)


def test_max_nesting_depth():
    with pytest.raises(ExceededMaxNestingDepth):
        contains_all_from({"a": {"b": {}}}, {"a": {"b": {}}}, max_nesting_depth=2)
