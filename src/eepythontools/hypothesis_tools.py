"""Tools and strategies to be used with Hypothesis."""
from collections.abc import Callable
from typing import (
    Any,
)

# from hypothesis.strategies import composite
# from hypothesis.strategies import SearchStrategy
from hypothesis import strategies as st


@st.composite
def anytuple(draw: Callable[[Any], Any]) -> Any:
    """Hypothesis strategy that returns a tuple containing anything."""
    return draw(st.deferred(lambda: st.tuples(anything())))


@st.composite
def anylist(draw: Callable[[Any], Any]) -> Any:
    """Hypothesis strategy that returns a list containing anything."""
    return draw(st.deferred(lambda: st.lists(anything())))


@st.composite
def anyiterable(draw: Callable[[Any], Any]) -> Any:
    """Hypothesis strategy that returns an iterable containing anything."""
    return draw(st.deferred(lambda: st.iterables(anything())))


@st.composite
def anydict(draw: Callable[[Any], Any]) -> Any:
    """Hypothesis strategy that returns a dict containing any values."""
    return draw(st.deferred(lambda: st.dictionaries(st.text(), anything())))  # fmt: skip # noqa: E501 pylint: disable=C0301


@st.composite
def anything(draw: Callable[[Any], Any]) -> Any:
    """
    Hypothesis strategy that returns a wide range of values.

    Draws None, bool, str, int, float, date/time types, timedelta, bytes, list,
    iterator or dict with str keys.  Never a tuple, set, complex or object.
    """
    return draw(
        st.none()
        | st.booleans()
        | st.characters()
        | st.integers()
        | st.floats()
        | st.dates()
        | st.times()
        | st.datetimes()
        | st.timedeltas()
        | st.text()
        | st.binary()
        | anylist()
        | anyiterable()
        | anydict()
    )
