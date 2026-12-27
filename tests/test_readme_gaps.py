"""Facts the README states about gaps a cold reader could only guess at."""

import inspect
import threading
from collections import OrderedDict
from datetime import UTC, datetime, timedelta

import pytest
from hypothesis import given, settings

from eepythontools import graph_tools
from eepythontools.collection_tools import (
    ExceededMaxNestingDepth,
    contains_all_from,
)
from eepythontools.date_time_tools import TimeOut
from eepythontools.function_tools import call_based_on_type
from eepythontools.graph_tools import Graph, GraphNode, GraphNodePermissionDeniedError
from eepythontools.hypothesis_tools import (
    anydict,
    anyiterable,
    anylist,
    anything,
    anytuple,
)
from eepythontools.inheritable_object import InheritableObject
from eepythontools.network_tools.generic_pubsub import Publisher


def test_gap02_any_two_non_string_iterables_compare_by_items() -> None:
    assert contains_all_from({1, 2, 3}, [1, 2])
    assert contains_all_from([1, 2, 3], {1})
    assert contains_all_from((1, 2), {1: "a"})
    assert contains_all_from({"a": 1}, ["a"])  # a mapping against a list: its keys
    assert not contains_all_from({"a": 1}, ["b"])


def test_gap03_contains_all_from_parameters() -> None:
    parameters = inspect.signature(contains_all_from).parameters
    assert list(parameters)[:4] == [
        "x_operand",
        "y_operand",
        "first_item_must_match",
        "max_nesting_depth",
    ]
    assert parameters["first_item_must_match"].default is False
    assert parameters["max_nesting_depth"].default == 10
    assert list(parameters)[4:] == ["_start_time", "_recursion_depth"]


def test_gap04_max_nesting_depth_is_per_call_and_positional() -> None:
    assert contains_all_from([[1]], [[1]])
    with pytest.raises(ExceededMaxNestingDepth):
        contains_all_from([[1]], [[1]], False, 2)
    with pytest.raises(ExceededMaxNestingDepth):
        contains_all_from([[1]], [[1]], max_nesting_depth=2)
    assert contains_all_from([[1]], [[1]], max_nesting_depth=4)
    assert contains_all_from([[1]], [[1]])  # the next call is back at the default


def test_gap08_timeout_argument_names_and_expiry_depends_on_end() -> None:
    now = datetime.now(UTC)
    by_name = TimeOut(start_time=now, end_time=None, time_out=timedelta(hours=1))
    assert by_name.end_time == now + timedelta(hours=1)
    parameters = inspect.signature(TimeOut).parameters
    assert list(parameters) == ["start_time", "end_time", "time_out"]
    assert all(p.default is inspect.Parameter.empty for p in parameters.values())
    future_start_past_end = TimeOut(
        now + timedelta(days=1), now - timedelta(days=1), None
    )
    assert future_start_past_end.isexpired()


def test_gap11_time_elapsed_keeps_growing_after_expiry() -> None:
    timer = TimeOut(datetime.now(UTC) - timedelta(seconds=100), None, timedelta(seconds=1))
    assert timer.isexpired()
    assert timer.time_elapsed() > timedelta(seconds=99)


def test_gap12_function_gets_the_value_then_extra_arguments() -> None:
    mapping: OrderedDict[type, object] = OrderedDict(
        [(int, lambda value, *args, **kwargs: (value, args, kwargs))]
    )
    assert call_based_on_type(mapping, True, "x", k=1) == (True, ("x",), {"k": 1})  # type: ignore[arg-type]


def test_gap13_first_key_is_in_the_mappings_own_order() -> None:
    int_first = {int: lambda v: "int", bool: lambda v: "bool"}
    bool_first = {bool: lambda v: "bool", int: lambda v: "int"}
    assert call_based_on_type(int_first, True) == "int"  # type: ignore[arg-type]
    assert call_based_on_type(bool_first, True) == "bool"  # type: ignore[arg-type]


def test_gap14_node_ids_edges_and_permission() -> None:
    graph = Graph()
    first, second = GraphNode(graph), GraphNode(graph)
    assert (first.node_id, second.node_id) == (1, 2)
    first.add_graph_neighbor(second)
    assert [connection.graph_neighbor for connection in first.edge] == [second]
    assert first.get_neighbors_with_attribute("node_id") == [second]
    assert first.get_neighbors_with_attribute("no_such_attribute") == []

    class Refuses(GraphNode):
        def request_to_add_graph_neighbor(self, neighbor: GraphNode) -> bool:
            return False

    strict = Graph(nodes_need_permission_to_add=True)
    with pytest.raises(GraphNodePermissionDeniedError):
        GraphNode(strict).add_graph_neighbor(Refuses(strict))
    GraphNode(Graph()).add_graph_neighbor(Refuses(Graph()))  # flag off: no question asked


def test_gap15_has_graph_neighbor_is_identity() -> None:
    graph = Graph()
    node, twin, other = GraphNode(graph), GraphNode(graph), GraphNode(graph)
    twin.node_id = node.node_id
    assert node == twin
    other.add_graph_neighbor(node)
    assert other.has_graph_neighbor(node)
    assert not other.has_graph_neighbor(twin)


def test_gap15_duplicates_are_appended_when_the_graph_allows_them() -> None:
    graph = Graph(graph_duplication_allowed=True)
    first, second = GraphNode(graph), GraphNode(graph)
    first.add_graph_neighbor(second)
    first.add_graph_neighbor(second)
    assert len(first.edge) == 2


@settings(max_examples=25, deadline=None)
@given(anytuple())
def test_gap16_anytuple_is_a_one_tuple(value: object) -> None:
    assert isinstance(value, tuple)
    assert len(value) == 1


@settings(max_examples=25, deadline=None)
@given(anything())
def test_gap16_anything_is_never_a_tuple(value: object) -> None:
    assert not isinstance(value, tuple)


def test_gap16_the_strategies_take_no_arguments() -> None:
    for strategy in (anytuple, anylist, anyiterable, anydict, anything):
        strategy()
        with pytest.raises(TypeError):
            strategy(3)


def test_gap17_inheritable_object_stores_nothing() -> None:
    assert vars(InheritableObject(1, 2, colour="red")) == {}


def test_gap21_default_buffer_size_and_return_value_ignored() -> None:
    buffers: list[object] = []
    done = threading.Event()

    def subscriber(buffer: object) -> bool:
        buffers.append(buffer)
        done.set()
        return False

    publisher = Publisher()
    publisher.add_subscriber("t", "n", subscriber)  # type: ignore[arg-type]
    assert done.wait(5)
    assert buffers[0].maxlen == 32  # type: ignore[attr-defined]
    publisher.publish("t", 1)
    assert list(buffers[0]) == [{"data": 1}]  # type: ignore[call-overload]


def test_gap21_an_expired_expiration_delivers_nothing() -> None:
    buffers: list[object] = []
    done = threading.Event()

    def subscriber(buffer: object) -> None:
        buffers.append(buffer)
        done.set()

    publisher = Publisher()
    publisher.add_subscriber("t", "n", subscriber)  # type: ignore[arg-type]
    assert done.wait(5)
    publisher.publish("t", "late", expiration=datetime.now() - timedelta(seconds=5))
    assert len(buffers[0]) == 0  # type: ignore[arg-type]
    publisher.publish("t", "ok", expiration=datetime.now() + timedelta(hours=1))
    assert list(buffers[0]) == [{"data": "ok"}]  # type: ignore[call-overload]


def test_gap24_buffer_full_raises_on_the_publish_that_reaches_the_size() -> None:
    buffers: list[object] = []
    done = threading.Event()

    def subscriber(buffer: object) -> None:
        buffers.append(buffer)
        done.set()

    publisher = Publisher(exception_on_buffer_full=True)
    publisher.add_subscriber("t", "n", subscriber, buffer_size=2)  # type: ignore[arg-type]
    assert done.wait(5)
    publisher.publish("t", 1)
    with pytest.raises(BufferError):
        publisher.publish("t", 2)
    assert list(buffers[0]) == [{"data": 1}, {"data": 2}]  # type: ignore[call-overload]
    with pytest.raises(BufferError):
        publisher.publish("t", 3)
    assert list(buffers[0]) == [{"data": 2}, {"data": 3}]  # type: ignore[call-overload]


def test_gap25_date_only_string_is_accepted_but_naive() -> None:
    timer = TimeOut(None, "2000-01-01", None)
    assert timer.end_time == datetime(2000, 1, 1)
    with pytest.raises(TypeError):
        timer.isexpired()
    assert TimeOut(None, "2000-01-01T00:00:00+02:00", None).isexpired()


def test_gap25_graph_exceptions_live_in_graph_tools() -> None:
    for name in (
        "GraphNodeDuplicationError",
        "GraphNeighborDoesNotExistError",
        "GraphNodePermissionDeniedError",
    ):
        assert issubclass(getattr(graph_tools, name), graph_tools.GraphError)


def test_repeats_in_the_second_list_are_not_used_up() -> None:
    from eepythontools.collection_tools import contains_all_from

    assert contains_all_from([1, 2], [1, 1])
    assert not contains_all_from([1], [1, 1])


def test_gap08_contains_all_from_timeout_is_a_reassignable_timedelta(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from eepythontools import collection_tools

    assert isinstance(collection_tools.CONTAINS_ALL_FROM_TIMEOUT, timedelta)
    assert collection_tools.CONTAINS_ALL_FROM_TIMEOUT == timedelta(seconds=30)
    assert contains_all_from([1], [1])
    monkeypatch.setattr(
        collection_tools, "CONTAINS_ALL_FROM_TIMEOUT", timedelta(seconds=-1)
    )
    with pytest.raises(collection_tools.ExceededMaxProcessingTime):
        contains_all_from([1], [1])
    monkeypatch.undo()
    assert contains_all_from([1], [1])


def test_gap11_start_none_is_read_once_as_aware_local_now() -> None:
    import time

    before = datetime.now(UTC)
    timer = TimeOut(None, None, timedelta(hours=1))
    after = datetime.now(UTC)
    start = timer.start_time
    assert start.tzinfo is not None
    assert start.utcoffset() == datetime.now().astimezone().utcoffset()
    assert before <= start <= after
    first_elapsed, first_remaining = timer.time_elapsed(), timer.time_remaining()
    time.sleep(0.05)
    assert timer.start_time is start
    assert timer.time_elapsed() > first_elapsed
    assert timer.time_remaining() < first_remaining
    assert timer.end_time == start + timedelta(hours=1)


def test_gap18_edge_fields_default_none_and_attribute_lookup_is_on_the_node() -> None:
    graph = Graph()
    first, second = GraphNode(graph), GraphNode(graph)
    first.add_graph_neighbor(second)
    (connection,) = first.edge
    assert isinstance(connection, graph_tools.GraphConnection)
    assert connection.graph_neighbor is second
    for name in ("direction", "distance", "capacity", "latency", "weight", "cost"):
        assert getattr(connection, name) is None
    assert first.get_neighbors_with_attribute("node_id") == [second]
    assert first.get_neighbors_with_attribute("weight") == []  # connection field
    second.colour = None  # type: ignore[attr-defined]
    assert first.get_neighbors_with_attribute("colour") == [second]  # value ignored


class _Refusing(GraphNode):
    def request_to_add_graph_neighbor(self, neighbor: GraphNode) -> bool:
        return False


def test_gap19_permission_hook_default_true_and_only_used_with_the_flag() -> None:
    graph = Graph()
    assert GraphNode(graph).request_to_add_graph_neighbor(GraphNode(graph)) is True
    with pytest.raises(TypeError):
        GraphNode(graph, 1)  # type: ignore[call-arg]
    first, refuser = GraphNode(graph), _Refusing(graph)
    first.add_graph_neighbor(refuser)  # flag not set: never asked
    assert first.has_graph_neighbor(refuser)
    strict = Graph(nodes_need_permission_to_add=True)
    a, b, c = GraphNode(strict), _Refusing(strict), GraphNode(strict)
    a.add_graph_neighbor(c)  # default hook allows
    with pytest.raises(GraphNodePermissionDeniedError):
        a.add_graph_neighbor(b)
    assert not a.has_graph_neighbor(b)


def test_gap20_add_asks_the_added_node_after_the_duplicate_check() -> None:
    calls: list[tuple[GraphNode, GraphNode]] = []

    class Recording(GraphNode):
        def request_to_add_graph_neighbor(self, neighbor: GraphNode) -> bool:
            calls.append((self, neighbor))
            return False

    graph = Graph(nodes_need_permission_to_add=True)
    first, second = GraphNode(graph), Recording(graph)
    with pytest.raises(GraphNodePermissionDeniedError):
        first.add_graph_neighbor(second)
    assert len(calls) == 1
    assert calls[0][0] is second
    assert calls[0][1] is first
    # An existing edge makes the duplicate error come first, with no permission call.
    first.edge.append(graph_tools.GraphConnection(second))
    with pytest.raises(graph_tools.GraphNodeDuplicationError):
        first.add_graph_neighbor(second)
    assert len(calls) == 1


def test_gap21_remove_all_default_asks_once_and_missing_edge_raises() -> None:
    asked: list[GraphNode] = []

    class Counting(GraphNode):
        def request_to_remove_graph_neighbor(self, neighbor: GraphNode) -> bool:
            asked.append(neighbor)
            return True

    graph = Graph(graph_duplication_allowed=True, nodes_need_permission_to_remove=True)
    first, second = GraphNode(graph), Counting(graph)
    for _ in range(3):
        first.add_graph_neighbor(second)
    first.remove_graph_neighbor(second, remove_all=False)
    assert len(first.edge) == 2
    assert len(asked) == 1
    first.remove_graph_neighbor(second)
    assert first.edge == []
    assert len(asked) == 2
    with pytest.raises(graph_tools.GraphNeighborDoesNotExistError):
        first.remove_graph_neighbor(second)
    assert len(asked) == 2


def test_gap24_aware_expiration_raises_only_with_a_subscriber() -> None:
    publisher = Publisher()
    aware = datetime.now(UTC) + timedelta(hours=1)
    publisher.publish("t", 1, expiration=aware)  # no subscriber: nothing compared
    done = threading.Event()
    publisher.add_subscriber("t", "n", lambda buffer: done.set() or True, buffer_size=1)
    assert done.wait(5)
    with pytest.raises(TypeError):
        publisher.publish("t", 2, expiration=aware)


def test_gap24_expired_publish_returns_without_buffer_error() -> None:
    publisher = Publisher(exception_on_buffer_full=True)
    buffers: list[object] = []
    done = threading.Event()

    def subscriber(buffer: object) -> bool:
        buffers.append(buffer)
        done.set()
        return True

    publisher.add_subscriber("t", "n", subscriber, buffer_size=1)  # type: ignore[arg-type]
    assert done.wait(5)
    with pytest.raises(BufferError):
        publisher.publish("t", 1)  # fills the one-item buffer
    expired = datetime.now() - timedelta(hours=1)
    publisher.publish("t", 2, expiration=expired)  # returns early, no BufferError
    assert list(buffers[0]) == [{"data": 1}]  # type: ignore[call-overload]
