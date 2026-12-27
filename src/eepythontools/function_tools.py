"""Tools that help with functions/methods."""
from collections import OrderedDict
from collections.abc import Callable
from typing import Any, TypeVar

T = TypeVar("T")


def call_based_on_type[T](
    type_to_func_mapping: OrderedDict[type, Callable[..., T]],
    variable: T,
    *args: Any,
    **kwargs: Any
) -> Any | None:
    """
    call_based_on_type calls Callable based on argument type.

    Each type stored as a key in type_to_func_mapping is compared against the type
    of the first argument after type_to_func_mapping to see if variable's type is
    a subclass of that key.  When it finds the first match, it calls the Callable
    that is stored as a value under that key and passes all arguments except the
    type_to_func_mapping to that Callable.

    Note: type_to_func_mapping is an OrderedDict (any mapping works) and is searched
    sequentially
    which means it is possible to register specific types first and more general
    types or even protocols later to handle any needs.

    :param type_to_func_mapping: Map from types (keys) to Callables (values).
    :type type_to_func_mapping: OrderedDict[type, Callable[..., Optional[Any]]]
    :param variable: The argument whose type determines which Callable is called.
    :type variable: Any
    :param args: Extra positional arguments passed on to the Callable.
    :param kwargs: Extra keyword arguments passed on to the Callable.
    :return: The return value from the Callable, or None if no key matches.
    :rtype: Any
    """
    for current_type, value in type_to_func_mapping.items():
        if issubclass(variable.__class__, current_type):
            return value(variable, *args, **kwargs)
    return None


def verify_operands_classes_and_forward_to_callable(
    x_operand: Any,
    y_operand: Any,
    operand_class: type,
    function: Callable[[Any, Any], Any],
) -> Any:
    """
    verify_operands_classes_and_forward_to_callable verifies both operands are
    of type operand_class before calling function.

    :param x_operand: First operand.
    :type x_operand: Any
    :param y_operand: Second operand.
    :type y_operand: Any
    :param operand_class: type to compare against.
    :type operand_class: type
    :param function: callable to call.
    :type function: Callable[[Any, Any], Any]
    :raises TypeError: if either operand is not of operand_class.
    :return: The return value of the callable, in any.
    :rtype: Any
    """
    if isinstance(x_operand, operand_class) and isinstance(y_operand, operand_class):
        return function(x_operand, y_operand)
    raise TypeError("x_operand and y_operand are not both ", operand_class)
