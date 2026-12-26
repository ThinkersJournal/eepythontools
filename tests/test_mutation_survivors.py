"""Behaviour that mutation testing showed no test was holding."""

from datetime import datetime, timedelta
from typing import Any

import pytest

from eepythontools.collection_tools import (
    CONTAINS_ALL_FROM_TIMEOUT,
    ExceededMaxNestingDepth,
    ExceededMaxProcessingTime,
    _iterable_contains_all_from_iterable,
    _mapping_contains_all_from_mapping,
    contains_all_from,
    is_in_list,
)


def nested(levels: int) -> Any:
    value: Any = 1
    for _ in range(levels):
        value = [value]
    return value


def test_the_default_nesting_limit_is_exact() -> None:
    assert contains_all_from(nested(8), nested(8))
    with pytest.raises(ExceededMaxNestingDepth):
        contains_all_from(nested(9), nested(9))


def test_a_list_does_not_contain_a_string_of_its_items() -> None:
    assert not contains_all_from(["a"], "a")


def test_a_mapping_compared_with_a_number_is_just_unequal() -> None:
    assert not contains_all_from({"a": 1}, 5)


def test_a_number_compared_with_a_list_is_just_unequal() -> None:
    assert not contains_all_from(5, [1])
    assert not contains_all_from([1], 5)


def test_a_comparison_past_its_time_limit_raises() -> None:
    with pytest.raises(ExceededMaxProcessingTime):
        contains_all_from(1, 1, _start_time=datetime.now() - timedelta(minutes=1))


class Loose(dict):
    """Equal to any dict, so only contains_all_from can tell candidates apart."""

    def __eq__(self, other: object) -> bool:
        return isinstance(other, dict)

    __hash__ = None


def test_is_in_list_tries_later_equal_items() -> None:
    wanted = Loose(a=1)
    assert is_in_list(wanted, [{"b": 2}, {"a": 1}])
    assert is_in_list(wanted, [{"b": 2}, {"c": 3}, {"a": 1}])
    assert not is_in_list(wanted, [{"b": 2}, {"c": 3}])
    assert not is_in_list(wanted, [{"b": 2}])
    assert not is_in_list(wanted, [{"b": 2}, {"c": 3}, {"d": 4}])
    assert is_in_list(wanted, [0, {"b": 2}, {"a": 1}])
    assert is_in_list(wanted, [{"b": 2}] * 4 + [{"a": 1}])


def test_is_in_list_can_stop_at_the_first_equal_item() -> None:
    assert not is_in_list(Loose(a=1), [{"b": 2}, {"a": 1}], True)
    assert not is_in_list(Loose(a=1), [{"b": 2}], True)


def test_the_time_limit_message_reads_as_a_sentence() -> None:
    long_ago = datetime.now() - timedelta(minutes=1)
    for check, operands in (
        (_mapping_contains_all_from_mapping, ({}, {})),
        (_iterable_contains_all_from_iterable, ([], [])),
    ):
        with pytest.raises(ExceededMaxProcessingTime, match=" exceeded time out"):
            check(*operands, _start_time=long_ago)


def test_the_time_limit_is_thirty_seconds() -> None:
    assert CONTAINS_ALL_FROM_TIMEOUT == timedelta(seconds=30)


def test_a_depth_already_past_the_limit_raises() -> None:
    with pytest.raises(ExceededMaxNestingDepth):
        contains_all_from(1, 1, _recursion_depth=20)


def test_equal_strings_built_separately_match() -> None:
    assert contains_all_from("".join(["ab", "cd"]), "".join(["a", "bcd"]))


def test_the_default_nesting_limit_counts_lists_and_mappings_together() -> None:
    """Eight containers compare and nine raise, whichever mix of lists and mappings."""

    def mixed(levels: int) -> Any:
        value: Any = 1
        for level in range(levels):
            value = {"a": value} if level % 2 else [value]
        return value

    assert contains_all_from(mixed(8), mixed(8))
    with pytest.raises(ExceededMaxNestingDepth):
        contains_all_from(mixed(9), mixed(9))
    assert contains_all_from([{"a": nested(6)}], [{"a": nested(6)}])  # 8 containers
    with pytest.raises(ExceededMaxNestingDepth):
        contains_all_from([{"a": nested(7)}], [{"a": nested(7)}])  # 9 containers
