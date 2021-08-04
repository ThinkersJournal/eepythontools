"""Tools and strategies to be used with Hypothesis."""
from typing import Any
from typing import Tuple
from typing import Callable  # pylint: disable=W0611
from typing import List
from typing import Iterable
from typing import Dict

# from hypothesis.strategies import composite
# from hypothesis.strategies import SearchStrategy
from hypothesis import strategies as st


@st.composite
def anytuple(draw: Callable[[Any], Any]) -> st.SearchStrategy[Tuple[Any]]:
    """Hypothesis strategy that returns a tuple containing anything."""
    return draw(st.deferred(lambda: st.tuples(anything())))  # type: ignore[no-any-return]


@st.composite
def anylist(draw: Callable[[Any], Any]) -> st.SearchStrategy[List[Any]]:
    """Hypothesis strategy that returns a list containing anything."""
    return draw(st.deferred(lambda: st.lists(anything())))  # type: ignore[no-any-return]


@st.composite
def anyiterable(draw: Callable[[Any], Any]) -> st.SearchStrategy[Iterable[Any]]:
    """Hypothesis strategy that returns an iterable containing anything."""
    return draw(st.deferred(lambda: st.iterables(anything())))  # type: ignore[no-any-return]


@st.composite
def anydict(draw: Callable[[Any], Any]) -> st.SearchStrategy[Dict[str, Any]]:
    """Hypothesis strategy that returns a dict containing any values."""
    return draw(st.deferred(lambda: st.dictionaries(st.text(), anything())))  # type: ignore[no-any-return]  # fmt: skip # noqa: E501 pylint: disable=C0301


@st.composite
def anything(draw: Callable[[Any], Any]) -> Any:
    """Hypothesis strategy that returns anything."""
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
