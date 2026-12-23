"""Tools relating to lists."""
from collections.abc import Iterable
from typing import Any


def remove_from_iterable(
    the_iterable: Iterable[Any], items_to_remove: Iterable[Any]
) -> Iterable[Any] | None:
    """
    remove_from_iterable removes any items in items_to_remove from the_iterable.

    :param the_iterable: Source iterable to remove items from.
    :type the_iterable: Iterable[Any]
    :param items_to_remove: Iterable containing items to be removed.
    :type items_to_remove: Iterable[Any]
    :return: Iterable containing all remaining items or None if no items left.
    :rtype: Union[Iterable[Any], None]
    """
    unwanted = list(items_to_remove)
    return [item for item in the_iterable if item not in unwanted] or None
