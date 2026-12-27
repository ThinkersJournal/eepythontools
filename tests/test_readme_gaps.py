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
