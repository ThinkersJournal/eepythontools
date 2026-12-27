"""Various comparitor functions."""
from collections.abc import Iterable, Mapping
from datetime import datetime, timedelta
from math import isnan
from typing import (
    Any,
    TypeVar,
)

UnknownType = TypeVar("UnknownType")


class ExceededMaxNestingDepth(Exception):
    """Error returned when a recursive function has recursed too deep."""


class ExceededMaxProcessingTime(Exception):
    """Error returned when a recursive function takes too long."""


def _mapping_contains_all_from_mapping(
    x_operand: Mapping[Any, Any],
    y_operand: Mapping[Any, Any],
    _start_time: datetime | None,
    _recursion_depth: int = 0,
    max_nesting_depth: int = 10,
) -> bool:
    """
    _mapping_contains_all_from_mapping internal function to verify mappings.

    This function is used internally by contains_all_from() and is not meant
    to be called by itself.

    :param x_operand: Super-Mapping
    :type x_operand: Mapping[Any, Any]
    :param y_operand: Sub-Mapping
    :type y_operand: Mapping[Any, Any]
    :param _start_time: Time comparison started.
    :type _start_time: Optional[datetime]
    :raises ExceededMaxProcessingTime: Raised if max time expires.
    :return: Whether x_operand contains everything from y_operand.
    :rtype: bool
    """
    if _start_time is None:
        _start_time = datetime.now()
    if _start_time + CONTAINS_ALL_FROM_TIMEOUT <= datetime.now():
        raise ExceededMaxProcessingTime(__name__ + " exceeded time out limit.")

    if x_operand.keys() >= y_operand.keys():
        return all(
            contains_all_from(
                x_operand[currentkey],
                y_operand[currentkey],
                max_nesting_depth=max_nesting_depth,
                _start_time=_start_time,
                _recursion_depth=_recursion_depth,
            )
            for currentkey in y_operand
        )
    return False


def _iterable_contains_all_from_iterable(
    x_operand: Iterable[Any],
    y_operand: Iterable[Any],
    first_item_must_match: bool = False,
    _start_time: datetime | None = None,
    _recursion_depth: int = 0,
    max_nesting_depth: int = 10,
) -> bool:
    """
    _iterable_contains_all_from_iterable internal function to verify iterables.

    This function is used internally by contains_all_from() and is not meant
    to be called by itself.

    :param x_operand: Super-Iterable
    :type x_operand: Iterable[Any]
    :param y_operand: Sub-Iterable
    :type y_operand: Iterable[Any]
    :param first_item_must_match: [description], Check values of additional matches?
    :type first_item_must_match: bool, optional
    :param _start_time: Time comparison started.
    :type _start_time: Optional[datetime], optional
    :raises ExceededMaxProcessingTime: Raised if max time expires.
    :return: Whether x_operand contains everything from y_operand.
    :rtype: bool
    """
    _start_time = datetime.now() if _start_time is None else _start_time

    if _start_time + CONTAINS_ALL_FROM_TIMEOUT <= datetime.now():
        raise ExceededMaxProcessingTime(__name__ + " exceeded time out limit.")

    x_as_list = list(x_operand)
    y_as_list = list(y_operand)

    if not x_as_list:
        return not y_as_list

    if len(x_as_list) < len(y_as_list):
        return False

    return all(
        is_in_list(
            current_item,
            x_as_list,
            first_item_must_match,
            max_nesting_depth,
            _start_time,
            _recursion_depth,
        )
        for current_item in y_as_list
    )


def is_in_list(
    the_item: Any,
    the_list: list[Any],
    first_item_must_match: bool = False,
    max_nesting_depth: int = 10,
    _start_time: datetime | None = None,
    _recursion_depth: int = 0,
) -> bool:
    """
    is_in_list Checks to see if the_item is in the_list.

    The_item is in the_list if it equals (==) an element of the_list and
    contains_all_from(the_item, that element) is true.

    :param the_item: Item to look for.
    :type the_item: Any
    :param the_list: List to search in.
    :type the_list: List[Any]
    :param first_item_must_match: If True, only the first element equal to
        the_item is tried; later equal elements are not checked.  Defaults to False.
    :type first_item_must_match: bool, optional
    :param max_nesting_depth: Max depth of nesting, defaults to 10.
    :type max_nesting_depth: int, optional
    :param _start_time: Internal; time the comparison started.
    :param _recursion_depth: Internal; nesting depth already compared.
    :raises ExceededMaxProcessingTime: Propagated from contains_all_from.
    :raises ExceededMaxNestingDepth: Propagated from contains_all_from.
    :return: Whether the_list contains the_item.
    :rtype: bool
    """
    def matches(candidate: Any) -> bool:
        return contains_all_from(
            the_item,
            candidate,
            max_nesting_depth=max_nesting_depth,
            _start_time=_start_time,
            _recursion_depth=_recursion_depth,
        )

    try:
        last_match_index = the_list.index(the_item)
    except ValueError:
        return False
    the_item_is_match: bool = matches(the_list[last_match_index])
    if the_item_is_match:
        return True
    if first_item_must_match:
        return False

    number_of_remaining_occurances = the_list.count(the_item) - 1
    while number_of_remaining_occurances > 0:
        last_match_index = the_list.index(the_item, last_match_index + 1)
        the_item_is_match = matches(the_list[last_match_index])
        if the_item_is_match:
            return True
        number_of_remaining_occurances = number_of_remaining_occurances - 1
    return False


# Default timeout value for contains_all_from
CONTAINS_ALL_FROM_TIMEOUT = timedelta(seconds=30)


def contains_all_from[UnknownType](
    x_operand: UnknownType,
    y_operand: UnknownType,
    first_item_must_match: bool = False,
    max_nesting_depth: int = 10,
    _start_time: datetime | None = None,
    _recursion_depth: int = 0,
) -> bool:
    """contains_all_from recursively checks that x_operand contains all of y_operand.

    Mappings need a superset of keys with containing values; other iterables
    must contain a match for every item of y_operand.  Strings and bytes are
    compared whole, NaN matches only NaN, and anything else uses ==.

    :param x_operand: The superset.
    :type x_operand: T
    :param y_operand: The prospective subset, contained in x_operand.
    :type y_operand: T
    :param first_item_must_match: Passed on to is_in_list when matching iterable
        items; defaults to False.
    :type first_item_must_match: bool, optional
    :param max_nesting_depth: Max depth of nesting, defaults to 10.
    :type max_nesting_depth: int, optional
    :param _start_time: Time comparison started, defaults to None.
    :type _start_time: datetime, optional
    :param _recursion_depth: Nesting depth already compared, defaults to 0.
    :type _recursion_depth: int, optional
    :raises ExceededMaxProcessingTime: Reached time_out before failing a match.
    :raises ExceededMaxNestingDepth: Reached max_nesting_depth before failing a match.
    :return: Whether or not x contains all of y.
    :rtype: bool
    """
    _recursion_depth += 1

    start_time = datetime.now() if _start_time is None else _start_time

    if start_time + CONTAINS_ALL_FROM_TIMEOUT <= datetime.now():
        raise ExceededMaxProcessingTime(__name__ + " exceeded time out limit.")

    if _recursion_depth >= max_nesting_depth:
        raise ExceededMaxNestingDepth(__name__ + " exceeded maximum nesting depth.")

    # NaN matches only NaN.
    if isinstance(y_operand, float) and isnan(y_operand):
        return isinstance(x_operand, float) and isnan(x_operand)

    # Strings are compared whole: their items are strings again, without end.
    if isinstance(x_operand, (str, bytes)) or isinstance(y_operand, (str, bytes)):
        return x_operand == y_operand

    if isinstance(x_operand, Mapping) and isinstance(y_operand, Mapping):
        return _mapping_contains_all_from_mapping(
            x_operand, y_operand, start_time, _recursion_depth, max_nesting_depth
        )

    if isinstance(x_operand, Iterable) and isinstance(y_operand, Iterable):
        return _iterable_contains_all_from_iterable(
            x_operand,
            y_operand,
            first_item_must_match=first_item_must_match,
            _start_time=start_time,
            _recursion_depth=_recursion_depth,
            max_nesting_depth=max_nesting_depth,
        )

    return bool(x_operand == y_operand)
