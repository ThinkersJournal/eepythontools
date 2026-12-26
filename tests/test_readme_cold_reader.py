"""README sentences added after a README-only reader's guesses."""

import threading
import time
from collections import OrderedDict
from datetime import UTC, datetime, timedelta

import pytest

from eepythontools.collection_tools import contains_all_from
from eepythontools.date_time_tools import TimeOut
from eepythontools.finance_tools import is_valid_cusip
from eepythontools.function_tools import call_based_on_type
from eepythontools.graph_tools import Graph, GraphNeighborDoesNotExistError, GraphNode
from eepythontools.iterable_tools import remove_from_iterable
from eepythontools.network_tools.generic_pubsub import Publisher
from eepythontools.process_tools import RunRepeatedly
from eepythontools.unicode_tools import compare_caseless, greater_than_caseless


def test_list_order_is_ignored_and_repeats_are_counted() -> None:
    assert contains_all_from([1, 2, 3], [3, 1])
    assert not contains_all_from([1], [1, 1])


def test_an_end_beats_a_duration_and_remaining_goes_negative() -> None:
    now = datetime.now(UTC)
    both = TimeOut(now, now + timedelta(hours=1), timedelta(seconds=1))
    assert not both.isexpired()
    assert both.time_remaining() > timedelta(minutes=59)
    past = TimeOut("2000-01-01T00:00:00Z", "2000-01-02T00:00:00Z", None)
    assert past.isexpired()
    assert past.time_remaining() < timedelta(0)
    future = TimeOut("2100-01-01T00:00:00+00:00", "2100-01-02T00:00:00+00:00", None)
    assert future.time_remaining() > timedelta(days=20000)


def test_naive_strings_fail_only_when_compared() -> None:
    timeout = TimeOut("2000-01-01T00:00:00", "2000-01-02T00:00:00", None)
    with pytest.raises(TypeError):
        timeout.isexpired()


def test_cusip_takes_lower_case_and_only_strings() -> None:
    assert is_valid_cusip("38259p508") and is_valid_cusip("38259P508")
    with pytest.raises(TypeError):
        is_valid_cusip(123)  # type: ignore[arg-type]


def test_remove_from_iterable_removes_every_occurrence_and_returns_a_list() -> None:
    assert remove_from_iterable((1, 2, 1), [1]) == [2]
    assert remove_from_iterable("abc", ["a"]) == ["b", "c"]
    assert remove_from_iterable([], [1]) is None


def test_caseless_normalises_but_does_not_strip_accents() -> None:
    assert compare_caseless("e\u0301", "\u00e9")
    assert not compare_caseless("e", "\u00e9")
    assert greater_than_caseless("b", "A")


def test_call_based_on_type_takes_any_mapping_and_forwards_arguments() -> None:
    assert call_based_on_type({int: lambda v, *a, **k: (v, a, k)}, 1, 2, x=3) == (
        1,
        (2,),
        {"x": 3},
    )
    handlers = OrderedDict([(int, lambda v: "n")])
    assert call_based_on_type(handlers, 1) == "n"


def test_a_node_may_neighbour_itself_and_removing_a_stranger_raises() -> None:
    graph = Graph()
    first, second = GraphNode(graph), GraphNode(graph)
    first.add_graph_neighbor(first)
    assert first.has_graph_neighbor(first)
    with pytest.raises(GraphNeighborDoesNotExistError):
        first.remove_graph_neighbor(second)


def test_pubsub_edges() -> None:
    publisher = Publisher()
    publisher.publish("nobody", "x")
    with pytest.raises(KeyError):
        publisher.remove_subscriber("nobody", "me")
    buffers: list = []
    publisher.add_subscriber("n", "me", buffers.append)
    publisher.add_subscriber("n", "me", buffers.append)
    deadline = time.monotonic() + 5
    while len(buffers) < 2 and time.monotonic() < deadline:
        time.sleep(0.01)
    publisher.publish("n", "x")
    assert list(buffers[0]) == []
    assert list(buffers[1]) == [{"data": "x"}]
    with pytest.raises(KeyError):
        publisher.remove_subscriber("n", "zzz")


def test_run_repeatedly_passes_arguments() -> None:
    seen: list = []
    done = threading.Event()

    def record(*args: int, **kwargs: int) -> None:
        seen.append((args, kwargs))
        done.set()

    repeater = RunRepeatedly(0.01, record, 1, k=2)
    assert done.wait(5)
    repeater.stop()
    assert seen[0] == ((1,), {"k": 2})


def test_a_mapping_inside_a_list_must_be_equal_not_contained() -> None:
    assert contains_all_from({"a": [1, 2]}, {"a": [2]})
    assert not contains_all_from([{"a": [1, 2]}], [{"a": [2]}])


def test_naive_datetimes_fail_only_when_compared() -> None:
    timeout = TimeOut(datetime(2000, 1, 1), datetime(2000, 1, 2), None)
    with pytest.raises(TypeError):
        timeout.isexpired()


def test_sets_are_subsets_bytes_are_whole_and_leaves_use_equality() -> None:
    assert contains_all_from({1, 2, 3}, {1, 2}) and not contains_all_from({1}, {1, 2})
    assert not contains_all_from(b"abc", b"ab") and contains_all_from(b"abc", b"abc")
    assert contains_all_from(1, 1) and not contains_all_from(1, 2)
    assert not contains_all_from({"a": 1}, {"b": 1}) and not contains_all_from(
        {"a": 1}, {"a": 2}
    )


def test_timeout_inputs_and_negative_elapsed_before_the_start() -> None:
    soon = datetime.now(UTC) + timedelta(days=1)
    assert TimeOut(soon, None, timedelta(days=1)).time_elapsed() < timedelta(0)
    with pytest.raises(TypeError):
        TimeOut(None, None, 60)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        TimeOut("1 Jan 2000", "2 Jan 2000", None)


def test_a_tuple_of_types_is_a_key_and_graph_nodes_are_unhashable() -> None:
    assert call_based_on_type({(int, str): lambda v: "hit"}, "s") == "hit"
    node = GraphNode(Graph())
    with pytest.raises(TypeError):
        hash(node)
    assert not hasattr(Graph(), "nodes")


def test_the_repeater_thread_is_not_a_daemon() -> None:
    repeater = RunRepeatedly(0.05, lambda: None)
    try:
        timers = [t for t in threading.enumerate() if isinstance(t, threading.Timer)]
        assert timers and not any(t.daemon for t in timers)
    finally:
        repeater.stop()


def test_naive_start_fails_in_elapsed_and_remaining_too() -> None:
    timeout = TimeOut(datetime(2000, 1, 1), datetime(2000, 1, 2), None)
    with pytest.raises(TypeError):
        timeout.time_elapsed()
    with pytest.raises(TypeError):
        timeout.time_remaining()
