"""One test per docstring claim written or corrected in the docstring census."""
import threading
import time
from collections import OrderedDict, deque
from datetime import datetime, timedelta

import pytest
from hypothesis import given, settings

from eepythontools.collection_tools import (
    ExceededMaxNestingDepth,
    contains_all_from,
    is_in_list,
)
from eepythontools.date_time_tools import TimeOut
from eepythontools.finance_tools import is_valid_cusip
from eepythontools.function_tools import call_based_on_type
from eepythontools.graph_tools import (
    Direction,
    Graph,
    GraphConnection,
    GraphNeighborDoesNotExistError,
    GraphNode,
    GraphNodeDuplicationError,
    GraphNodePermissionDeniedError,
)
from eepythontools.hypothesis_tools import anything
from eepythontools.iterable_tools import remove_from_iterable
from eepythontools.network_tools.generic_pubsub import Publisher
from eepythontools.process_tools import RunRepeatedly


class Loose(dict):
    """Equal to any dict, so only contains_all_from tells candidates apart."""

    def __eq__(self, other: object) -> bool:
        return isinstance(other, dict)

    __hash__ = None


# collection_tools
def test_is_in_list_first_item_must_match_tries_only_the_first_equal_item():
    wanted = Loose(a=1)
    assert is_in_list(wanted, [{"b": 2}, {"a": 1}])
    assert not is_in_list(wanted, [{"b": 2}, {"a": 1}], first_item_must_match=True)


def test_is_in_list_propagates_the_nesting_error():
    with pytest.raises(ExceededMaxNestingDepth):
        is_in_list([1], [[1]], max_nesting_depth=1)


def test_contains_all_from_x_is_the_superset():
    assert contains_all_from([1, 2], [1])
    assert not contains_all_from([1], [1, 2])


def test_contains_all_from_mapping_needs_a_key_superset():
    assert contains_all_from({"a": 1, "b": 2}, {"a": 1})
    assert not contains_all_from({"a": 1}, {"a": 1, "b": 2})


def test_contains_all_from_strings_are_whole_and_nan_matches_only_nan():
    assert not contains_all_from("abc", "a")
    assert contains_all_from("abc", "abc")
    assert contains_all_from(float("nan"), float("nan"))
    assert not contains_all_from(1.0, float("nan"))


def test_contains_all_from_other_values_use_equality():
    assert contains_all_from(3, 3)
    assert not contains_all_from(3, 4)


# date_time_tools
def test_timeout_starts_no_background_thread():
    before = threading.active_count()
    TimeOut(None, None, timedelta(hours=1))
    assert threading.active_count() == before


def test_timeout_needs_end_time_or_time_out():
    with pytest.raises(SyntaxError):
        TimeOut(None, None, None)


def test_timeout_start_time_is_not_optional():
    with pytest.raises(TypeError):
        TimeOut()  # type: ignore[call-arg]


def test_timeout_end_time_wins_over_time_out():
    timer = TimeOut("2000-01-01T00:00:00+00:00", "2000-01-02T00:00:00+00:00", timedelta(1))
    assert timer.end_time - timer.start_time == timedelta(days=1)
    timer = TimeOut("2000-01-01T00:00:00+00:00", "2000-01-01T00:00:10+00:00", timedelta(9))
    assert timer.end_time - timer.start_time == timedelta(seconds=10)


def test_timeout_fractional_seconds_only():
    timer = TimeOut("2000-01-01T00:00:00.5+00:00", "2000-01-01T00:00:01+00:00", None)
    assert timer.end_time - timer.start_time == timedelta(seconds=0.5)
    with pytest.raises(ValueError):
        TimeOut("2000-01-01T00:00.5+00:00", "2000-01-01T00:01+00:00", None)


def test_timeout_bad_iso_string_raises_value_error():
    with pytest.raises(ValueError):
        TimeOut("not a date", None, timedelta(1))


def test_timeout_naive_datetimes_fail_when_compared():
    timer = TimeOut(datetime(2000, 1, 1), datetime(2000, 1, 2), None)
    with pytest.raises(TypeError):
        timer.isexpired()


# finance_tools
def test_cusip_accepts_lower_case_and_rejects_non_str():
    assert is_valid_cusip("68389x105") == is_valid_cusip("68389X105") is True
    with pytest.raises(TypeError):
        is_valid_cusip(123456789)  # type: ignore[arg-type]


# function_tools
def test_call_based_on_type_no_match_is_none_and_args_are_forwarded():
    mapping = OrderedDict([(int, lambda value, *a, **k: (value, a, k))])
    assert call_based_on_type(mapping, 1, 2, key=3) == (1, (2,), {"key": 3})
    assert call_based_on_type(mapping, "text") is None


def test_call_based_on_type_accepts_a_plain_mapping_too():
    assert call_based_on_type({int: lambda value: value + 1}, 1) == 2


# hypothesis_tools
@settings(max_examples=50)
@given(anything())
def test_anything_never_draws_a_tuple_or_set(value):
    assert not isinstance(value, (tuple, set, frozenset, complex))


# iterable_tools
def test_remove_from_iterable_returns_a_list_or_none():
    assert isinstance(remove_from_iterable((1, 2), [2]), list)
    assert remove_from_iterable([], [1]) is None


# process_tools
def test_run_repeatedly_interval_is_in_seconds():
    calls: list[float] = []
    started = time.monotonic()
    runner = RunRepeatedly(0.2, lambda: calls.append(time.monotonic() - started))
    try:
        time.sleep(0.05)
        assert not calls
        time.sleep(0.6)
    finally:
        runner.stop()
    assert calls
    assert calls[0] >= 0.15


def test_run_repeatedly_start_restarts_after_stop_and_stop_is_idempotent():
    runner = RunRepeatedly(60, lambda: None)
    runner.stop()
    runner.stop()
    assert not runner.is_running
    runner.start()
    assert runner.is_running
    runner.start()
    assert runner.is_running
    runner.stop()


def test_run_repeatedly_stop_raises_only_when_the_timer_was_never_created():
    runner = RunRepeatedly(60, lambda: None)
    runner.stop()
    runner._timer = None
    with pytest.raises(TypeError):
        runner.stop()


# graph_tools
def test_direction_values():
    assert [d.value for d in Direction] == [1, 2, 3]


def test_graph_connection_defaults_and_equality_by_neighbour_identity():
    graph = Graph()
    a, b = GraphNode(graph), GraphNode(graph)
    connection = GraphConnection(a)
    assert connection.graph_neighbor is a
    assert [connection.direction, connection.distance, connection.capacity,
            connection.latency, connection.weight, connection.cost] == [None] * 6
    assert connection == GraphConnection(a)
    assert connection != GraphConnection(b)


def test_graph_ids_count_from_one_and_flags_default_false():
    graph = Graph()
    assert not (graph.graph_duplication_allowed or graph.nodes_need_permission_to_add
                or graph.nodes_need_permission_to_remove)
    first, second = GraphNode(graph), GraphNode(graph)
    assert (first.node_id, second.node_id) == (1, 2)
    assert first.edge == []
    assert first == first and first != GraphNode(Graph())


def test_graph_node_equality_needs_same_graph_and_id():
    one, other = GraphNode(Graph()), GraphNode(Graph())
    assert one.node_id == other.node_id and one != other


def test_get_neighbors_with_attribute_and_duplicates():
    graph = Graph(graph_duplication_allowed=True)
    a, b = GraphNode(graph), GraphNode(graph)
    b.special = True  # type: ignore[attr-defined]
    a.add_graph_neighbor(b)
    a.add_graph_neighbor(b)
    assert a.get_neighbors_with_attribute("special") == [b, b]
    assert a.get_neighbors_with_attribute("missing") == []


def test_remove_graph_neighbor_all_or_first_and_missing_raises():
    graph = Graph(graph_duplication_allowed=True)
    a, b = GraphNode(graph), GraphNode(graph)
    a.add_graph_neighbor(b)
    a.add_graph_neighbor(b)
    a.remove_graph_neighbor(b, remove_all=False)
    assert len(a.edge) == 1
    a.remove_graph_neighbor(b)
    assert a.edge == []
    with pytest.raises(GraphNeighborDoesNotExistError):
        a.remove_graph_neighbor(b)


def test_graph_permission_refusals_and_duplicate_error():
    class Refuser(GraphNode):
        def request_to_add_graph_neighbor(self, neighbor):
            return False

        def request_to_remove_graph_neighbor(self, neighbor):
            return False

    graph = Graph(nodes_need_permission_to_add=True, nodes_need_permission_to_remove=True)
    a, refuser = GraphNode(graph), Refuser(graph)
    with pytest.raises(GraphNodePermissionDeniedError):
        a.add_graph_neighbor(refuser)
    graph.nodes_need_permission_to_add = False
    a.add_graph_neighbor(refuser)
    with pytest.raises(GraphNodeDuplicationError):
        a.add_graph_neighbor(refuser)
    with pytest.raises(GraphNodePermissionDeniedError):
        a.remove_graph_neighbor(refuser)


# generic_pubsub
def _publisher_with(*names, **kwargs):
    publisher = Publisher(**kwargs)
    for name in names:
        publisher.add_subscriber("news", name, lambda buffer: True, buffer_size=2)
    return publisher


def test_publisher_defaults_and_public_subscriptions():
    publisher = Publisher()
    assert publisher.subscribers == {}
    assert publisher.public_subscriptions == ["__public_subscriptions__"]
    assert publisher.exception_on_buffer_full is False
    publisher.publish("news", 1)
    publisher.publish("quiet", 1, public_subscription=False)
    assert publisher.public_subscriptions == ["__public_subscriptions__", "news"]


def test_publish_buffers_are_bounded_deques_and_expiry_stops_delivery():
    publisher = _publisher_with("one")
    buffer = publisher.subscribers["news"]["one"]
    assert isinstance(buffer, deque) and buffer.maxlen == 2
    publisher.publish("news", 1, expiration=datetime.now() - timedelta(days=1))
    assert list(buffer) == []
    publisher.publish("news", 1)
    publisher.publish("news", 2)
    publisher.publish("news", 3)
    assert list(buffer) == [{"data": 2}, {"data": 3}]


def test_remove_subscriber_sends_shutdown_then_removes_and_unknown_raises():
    publisher = _publisher_with("one")
    buffer = publisher.subscribers["news"]["one"]
    publisher.remove_subscriber("news", "one")
    assert list(buffer) == [{"control": "shutdown"}]
    assert "one" not in publisher.subscribers["news"]
    with pytest.raises(KeyError):
        publisher.remove_subscriber("news", "one")
    with pytest.raises(KeyError):
        publisher.remove_subscriber("nope", "one")


def test_remove_subscription_shuts_down_every_subscriber_and_unknown_raises():
    publisher = _publisher_with("one", "two")
    buffers = list(publisher.subscribers["news"].values())
    publisher.remove_subscription("news")
    assert [list(b) for b in buffers] == [[{"control": "shutdown"}]] * 2
    assert "news" not in publisher.subscribers
    with pytest.raises(KeyError):
        publisher.remove_subscription("news")


def test_add_subscriber_runs_sender_function_with_its_buffer():
    seen = []
    done = threading.Event()

    def sender(buffer):
        seen.append(buffer)
        done.set()

    publisher = Publisher()
    publisher.add_subscriber("news", "one", sender)
    assert done.wait(5)
    assert seen[0] is publisher.subscribers["news"]["one"]
    assert seen[0].maxlen == 32
