"""Behaviour that mutation testing showed no test was holding."""

from datetime import datetime, timedelta
from typing import Any

import pytest

from eepythontools.collection_tools import (
    ExceededMaxNestingDepth,
    ExceededMaxProcessingTime,
    contains_all_from,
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
