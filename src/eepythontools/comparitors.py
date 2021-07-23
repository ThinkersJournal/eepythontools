"""Various comparitor functions."""
from datetime import datetime
from datetime import timedelta
from typing import cast
from typing import Dict
from typing import Iterator
from typing import List
from typing import TypeVar
from typing import Optional


UnknownType = TypeVar("UnknownType")


class ExceededMaxNestingDepth(Exception):
    """Error returned when a recursive function has recursed too deep."""


class ExceededMaxProcessingTime(Exception):
    """Error returned when a recursive function takes too long."""


def _dict_contains_all_from_dict(
    x_operand: Dict, y_operand: Dict, _start_time: Optional[datetime]
) -> bool:
    if _start_time is None:
        _start_time = datetime.now()
    if _start_time + CONTAINS_ALL_FROM_TIMEOUT <= datetime.now():
        raise ExceededMaxProcessingTime(__name__ + "exceeded time out limit.")

    xkeys = x_operand.keys()
    if set(xkeys) <= y_operand.keys():
        return all(
            contains_all_from(x_operand[currentkey], y_operand[currentkey])
            for currentkey in xkeys
        )
    return False


def _list_contains_all_from_list(
    x_operand: List,
    y_operand: List,
    first_item_must_match: bool = False,
    _start_time: Optional[datetime] = None,
) -> bool:

    if _start_time is None:
        _start_time = datetime.now()
    if _start_time + CONTAINS_ALL_FROM_TIMEOUT <= datetime.now():
        raise ExceededMaxProcessingTime(__name__ + "exceeded time out limit.")

    for current_item in x_operand:
        try:
            last_match_index = y_operand.index(current_item)
            current_item_is_match: bool = contains_all_from(
                current_item, y_operand[last_match_index]
            )
            if not current_item_is_match and first_item_must_match:
                return False
            number_of_remaining_occurances = y_operand.count(current_item) - 1
            while number_of_remaining_occurances > 0:
                last_match_index = y_operand.index(current_item, last_match_index + 1)
                current_item_is_match = contains_all_from(
                    current_item, y_operand[last_match_index]
                )
                if current_item_is_match:
                    return True
                number_of_remaining_occurances = number_of_remaining_occurances - 1
            return False
        except ValueError:
            return False
    return False


# Default timeout value for contains_all_from
CONTAINS_ALL_FROM_TIMEOUT = timedelta(seconds=30)


def contains_all_from(
    x_operand: UnknownType,
    y_operand: UnknownType,
    first_item_must_match: bool = False,
    max_nesting_depth: int = 10,
    _start_time: Optional[datetime] = None,
    _recursion_depth: int = 0,
) -> bool:
    """_internal_contains_all_from recursively ensures all values in x are in y.

    :param x_operand: The prospective subset.
    :type x_operand: T
    :param y_operand: The variable x is a subset of.
    :type y_operand: T
    :param first_item_must_match: If first key must match value, defaults to False.
    :type first_item_must_match: bool, optional
    :param max_nesting_depth: Max depth of nesting, defaults to 10.
    :type max_nesting_depth: int, optional
    :param _start_time: Time comparison started, defaults to 0.
    :type _start_time: datetime, optional
    :param _recursion_depth: Nesting depth already compared, defaults to 0.
    :type _recursion_depth: int, optional
    :raises ExceededMaxProcessingTime: Reached time_out before failing a match.
    :raises ExceededMaxNestingDepth: Reached max_nesting_depth before failing a match.
    :return: Whether or not x contains all of y.
    :rtype: bool
    """
    _recursion_depth += 1

    if _start_time is None:
        _start_time = datetime.now()

    if _start_time + CONTAINS_ALL_FROM_TIMEOUT <= datetime.now():
        raise ExceededMaxProcessingTime(__name__ + "exceeded time out limit.")

    if _recursion_depth >= max_nesting_depth:
        raise ExceededMaxNestingDepth(__name__ + "exceeded maximum nesting depth.")

    # If outer layer is a mapping we need to check the keys & values
    if "keys" in dir(x_operand):
        if "keys" not in dir(y_operand):
            return False
        # Appease MyPy with casts to Dict
        x_as_dict: Dict[str, UnknownType] = cast(Dict[str, UnknownType], x_operand)
        y_as_dict: Dict[str, UnknownType] = cast(Dict[str, UnknownType], y_operand)
        _dict_contains_all_from_dict(x_as_dict, y_as_dict, _start_time)

    # If outer layer is iterable we need to check each item
    try:
        # Appease MyPy with casts and convert to lists
        x_as_list: List[UnknownType] = list(cast(Iterator[UnknownType], x_operand))
        y_as_list: List[UnknownType] = list(cast(Iterator[UnknownType], y_operand))

        _list_contains_all_from_list(
            x_as_list, y_as_list, first_item_must_match, _start_time
        )

    except TypeError:
        pass

    # If outer layer is not a container (str, int, etc.) we directly compare it
    return x_operand == y_operand
