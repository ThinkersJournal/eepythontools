"""Tools relating to lists."""
from typing import Any, List
from typing import Iterable
from typing import Union


def remove_from_iterable(
    the_iterable: Iterable[Any], items_to_remove: Iterable[Any]
) -> Union[Iterable[Any], None]:
    """Remove all items in items_to_remove from the_iterable and return result"""
    new_iterable: List[Any]
    assert isinstance(the_iterable, Iterable)
    for item in the_iterable:
        if item not in items_to_remove:
            try:
                new_iterable.append(item)
            except NameError:
                new_iterable = [item]
    try:
        return new_iterable
    except NameError:
        return None
