"""The strategies in hypothesis_tools.py draw what their names say."""

from collections.abc import Iterator

from hypothesis import HealthCheck, given, settings

from eepythontools.hypothesis_tools import (
    anydict,
    anyiterable,
    anylist,
    anything,
    anytuple,
)

few = settings(max_examples=20, deadline=None, suppress_health_check=list(HealthCheck))


@few
@given(anytuple())
def test_anytuple_draws_tuples(value):
    assert isinstance(value, tuple)


@few
@given(anylist())
def test_anylist_draws_lists(value):
    assert isinstance(value, list)


@few
@given(anyiterable())
def test_anyiterable_draws_iterators(value):
    assert isinstance(value, Iterator)


@few
@given(anydict())
def test_anydict_draws_dicts_with_string_keys(value):
    assert all(isinstance(key, str) for key in value)


@few
@given(anything())
def test_anything_draws(value):
    pass
