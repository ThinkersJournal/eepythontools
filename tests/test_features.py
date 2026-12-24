"""ROADMAP rows 1 and 2: tcp_pubsub is removed, first_item_must_match is documented."""

import importlib
import inspect
from pathlib import Path

import pytest

from eepythontools.collection_tools import contains_all_from

README = (Path(__file__).resolve().parent.parent / "README.rst").read_text(encoding="utf-8")


def test_tcp_pubsub_is_gone() -> None:
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("eepythontools.network_tools.tcp_pubsub")
    assert "tcp_pubsub" not in README


NAN = float("nan")


@pytest.mark.parametrize(
    ("container", "wanted"),
    [
        ([1, 2, 3], [3, 1]),
        ([1], [1, 1]),
        ([{"a": 1}, {"a": 1}], [{"a": 1}]),
        ([{"a": 1, "b": 2}], [{"a": 1}]),
        ([1, 1.0, True], [1]),
        ([NAN], [NAN]),
        ({"a": [1, 2, 1]}, {"a": [1, 1]}),
    ],
)
def test_first_item_must_match_changes_nothing(container: object, wanted: object) -> None:
    forced = contains_all_from(container, wanted, first_item_must_match=True)
    assert forced == contains_all_from(container, wanted)


def test_the_parameter_is_still_accepted_and_the_readme_says_it_has_no_effect() -> None:
    assert "first_item_must_match" in inspect.signature(contains_all_from).parameters
    assert "``first_item_must_match`` is accepted and has no effect" in README
