"""inheritable_object and function_tools, tested directly (ROADMAP row 3)."""

from collections import OrderedDict
from typing import Any

import pytest

from eepythontools.function_tools import call_based_on_type
from eepythontools.inheritable_object import InheritableObject


class _Recorder:
    """A cooperative base that records how it was initialised."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        self.initialised_with = (args, kwargs)
        super().__init__()


def test_inheritable_object_accepts_any_arguments() -> None:
    InheritableObject()
    InheritableObject(1, 2, key="value")


def test_inheritable_object_calls_the_next_init_with_no_arguments() -> None:
    class Child(InheritableObject, _Recorder):
        pass

    child = Child(1, 2, key="value")

    assert child.initialised_with == ((), {})


def test_inheritable_object_is_a_plain_object_otherwise() -> None:
    assert InheritableObject.__mro__[1] is object
    assert not vars(InheritableObject()), "no instance attributes of its own"


def test_the_first_matching_type_wins_and_subclasses_match() -> None:
    handlers = OrderedDict([(int, lambda v: "int"), (bool, lambda v: "bool")])

    assert call_based_on_type(handlers, True) == "int"  # bool is an int, and int comes first
    assert (
        call_based_on_type(
            OrderedDict([(bool, lambda v: "bool"), (int, lambda v: "int")]), True
        )
        == "bool"
    )


def test_no_match_and_an_empty_mapping_give_none() -> None:
    assert call_based_on_type(OrderedDict([(int, lambda v: "int")]), "text") is None
    assert call_based_on_type(OrderedDict(), 1) is None


def test_the_handler_receives_the_value_first_and_its_result_is_returned() -> None:
    seen: list[Any] = []

    def handler(value: Any, *args: Any, **kwargs: Any) -> str:
        seen.append((value, args, kwargs))
        return "result"

    assert call_based_on_type({str: handler}, "x", 1, key=2) == "result"
    assert seen == [("x", (1,), {"key": 2})]


@pytest.mark.parametrize("value", [None, 1.5, [1], {"a": 1}])
def test_other_types_fall_through_to_none(value: Any) -> None:
    assert call_based_on_type({str: lambda v: "s", int: lambda v: "i"}, value) is None
