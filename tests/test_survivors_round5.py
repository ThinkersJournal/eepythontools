"""Behaviour that a mutation rerun on the smaller modules showed no test was holding."""

from collections import deque
from datetime import datetime, timedelta

import pytest

from eepythontools import graph_tools, unicode_tools
from eepythontools.finance_tools import is_valid_cusip
from eepythontools.function_tools import verify_operands_classes_and_forward_to_callable
from eepythontools.network_tools.generic_pubsub import Publisher
from eepythontools.process_tools import RunRepeatedly

# (smaller, larger) once case and composition are ignored.
ORDERED = ("a", "B")
SAME = ("a", "A")


def test_caseless_comparisons_agree_with_ordinary_ones() -> None:
    low, high = ORDERED
    assert unicode_tools.compare_caseless(*SAME)
    assert not unicode_tools.compare_caseless(low, high)
    assert not unicode_tools.compare_caseless(high, low)
    assert unicode_tools.less_than_caseless(low, high)
    assert not unicode_tools.less_than_caseless(high, low)
    assert not unicode_tools.less_than_caseless(*SAME)
    assert unicode_tools.less_than_or_equal_caseless(low, high)
    assert unicode_tools.less_than_or_equal_caseless(*SAME)
    assert not unicode_tools.less_than_or_equal_caseless(high, low)
    assert unicode_tools.greater_than_caseless(high, low)
    assert not unicode_tools.greater_than_caseless(low, high)
    assert not unicode_tools.greater_than_caseless(*SAME)
    assert unicode_tools.greater_than_or_equal_caseless(high, low)
    assert unicode_tools.greater_than_or_equal_caseless(*SAME)
    assert not unicode_tools.greater_than_or_equal_caseless(low, high)


@pytest.mark.parametrize("base", ["03783310", "17275R10", "38259P50", "9128285M", "05*@#A1B"])
def test_exactly_one_check_digit_makes_a_cusip_valid(base: str) -> None:
    assert [d for d in "0123456789" if is_valid_cusip(base + d)] != []
    assert len([d for d in "0123456789" if is_valid_cusip(base + d)]) == 1


@pytest.mark.parametrize(
    "cusip", ["037833100", "17275R102", "38259P508", "9128285M8", "594918104", "88160R101"]
)
def test_known_cusips_are_valid(cusip: str) -> None:
    assert is_valid_cusip(cusip)
    assert is_valid_cusip(cusip.lower())


def test_both_operands_must_be_of_the_class() -> None:
    def add(x: object, y: object) -> str:
        return "called"

    assert verify_operands_classes_and_forward_to_callable(1, 2, int, add) == "called"
    for x, y in ((1, "2"), ("1", 2), ("1", "2")):
        with pytest.raises(TypeError):
            verify_operands_classes_and_forward_to_callable(x, y, int, add)


def test_direction_values() -> None:
    assert [d.value for d in graph_tools.Direction] == [1, 2, 3]


def test_graph_defaults_and_ids_count_from_one() -> None:
    graph = graph_tools.Graph()
    assert not graph.graph_duplication_allowed
    assert not graph.nodes_need_permission_to_add
    assert not graph.nodes_need_permission_to_remove
    assert graph.highest_node_id == 0
    assert graph_tools.GraphNode(graph).node_id == 1
    assert graph_tools.GraphNode(graph).node_id == 2
    assert graph.highest_node_id == 2


def test_nodes_are_equal_only_to_themselves() -> None:
    graph, other_graph = graph_tools.Graph(), graph_tools.Graph()
    a, b = graph_tools.GraphNode(graph), graph_tools.GraphNode(graph)
    twin = graph_tools.GraphNode(other_graph)  # same id as a, other graph
    assert a == a
    assert a != b and b != a
    assert a != twin and twin != a
    assert a != 1
    assert not (a == "a")


def test_neighbours_in_other_graphs_with_the_same_id_are_not_neighbours() -> None:
    graph, other_graph = graph_tools.Graph(), graph_tools.Graph()
    a = graph_tools.GraphNode(graph)
    b, twin = graph_tools.GraphNode(graph), graph_tools.GraphNode(other_graph)
    a.add_graph_neighbor(b)
    assert a.has_graph_neighbor(b)
    assert not a.has_graph_neighbor(twin)
    with pytest.raises(graph_tools.GraphNeighborDoesNotExistError):
        a.remove_graph_neighbor(twin)
    a.add_graph_neighbor(twin)
    assert a.edge[0] != a.edge[1]
    assert a.edge[0] == a.edge[0]
    assert a.edge[0] != "connection"
    assert not (a.edge[1] == 2)


def test_neighbours_with_an_attribute() -> None:
    graph = graph_tools.Graph()
    a, b, c = (graph_tools.GraphNode(graph) for _ in range(3))
    b.marker = True  # type: ignore[attr-defined]
    a.add_graph_neighbor(b)
    a.add_graph_neighbor(c)
    assert a.get_neighbors_with_attribute("marker") == [b]
    assert a.get_neighbors_with_attribute("node_id") == [b, c]
    assert a.get_neighbors_with_attribute("missing") == []


def test_removing_duplicates_removes_all_by_default_or_one_on_request() -> None:
    graph = graph_tools.Graph(graph_duplication_allowed=True)
    a, b = graph_tools.GraphNode(graph), graph_tools.GraphNode(graph)
    for _ in range(3):
        a.add_graph_neighbor(b)
    a.remove_graph_neighbor(b, remove_all=False)
    assert len(a.edge) == 2
    a.remove_graph_neighbor(b)
    assert a.edge == []


def test_a_refusing_neighbour_blocks_removal_and_addition() -> None:
    class Refuser(graph_tools.GraphNode):
        def request_to_add_graph_neighbor(self, neighbor: graph_tools.GraphNode) -> bool:
            return False

        def request_to_remove_graph_neighbor(self, neighbor: graph_tools.GraphNode) -> bool:
            return False

    graph = graph_tools.Graph(
        nodes_need_permission_to_add=True, nodes_need_permission_to_remove=True
    )
    a, refuser = graph_tools.GraphNode(graph), Refuser(graph)
    with pytest.raises(graph_tools.GraphNodePermissionDeniedError):
        a.add_graph_neighbor(refuser)
    graph.nodes_need_permission_to_add = False
    a.add_graph_neighbor(refuser)
    with pytest.raises(graph_tools.GraphNodePermissionDeniedError):
        a.remove_graph_neighbor(refuser)


def noop(buffer: deque) -> bool:
    return True


def test_publish_defaults_make_the_subscription_public_once() -> None:
    publisher = Publisher()
    publisher.publish("news", 1)
    publisher.publish("news", 2)
    assert publisher.public_subscriptions.count("news") == 1
    publisher.publish("private", 1, public_subscription=False)
    assert "private" not in publisher.public_subscriptions


def test_a_full_buffer_does_not_raise_by_default() -> None:
    publisher = Publisher()
    publisher.add_subscriber("news", "one", noop, buffer_size=1)
    publisher.publish("news", 1)
    publisher.publish("news", 2)
    assert list(publisher.subscribers["news"]["one"]) == [{"data": 2}]


def test_a_buffer_with_room_does_not_raise() -> None:
    publisher = Publisher(exception_on_buffer_full=True)
    publisher.add_subscriber("news", "one", noop, buffer_size=2)
    publisher.publish("news", 1)
    publisher.add_subscriber("open", "two", noop)
    publisher.subscribers["open"]["two"] = deque()  # unbounded: never full
    publisher.publish("open", 1)
    publisher.publish("open", 2)


def test_default_buffer_size_is_32() -> None:
    publisher = Publisher()
    publisher.add_subscriber("news", "one", noop)
    assert publisher.subscribers["news"]["one"].maxlen == 32


def test_expired_messages_are_not_delivered() -> None:
    publisher = Publisher()
    publisher.add_subscriber("news", "one", noop)
    publisher.publish("news", "old", expiration=datetime.now() - timedelta(hours=1))
    assert list(publisher.subscribers["news"]["one"]) == []
    publisher.publish("news", "new", expiration=datetime.now() + timedelta(hours=1))
    assert list(publisher.subscribers["news"]["one"]) == [{"data": "new"}]


def test_removing_a_subscription_tells_each_subscriber_to_shut_down() -> None:
    publisher = Publisher()
    publisher.add_subscriber("news", "one", noop)
    buffer = publisher.subscribers["news"]["one"]
    publisher.remove_subscription("news")
    assert list(buffer) == [{"control": "shutdown"}]


def test_stop_marks_the_timer_not_running() -> None:
    timer = RunRepeatedly(60, lambda: None)
    assert timer.is_running
    timer.stop()
    assert not timer.is_running


# The private helpers and is_in_list carry their own defaults for the nesting depth
# (start at 0, stop at 10); nothing else passes them, so these pin them.
def _nested_lists(levels: int) -> object:
    value: object = 1
    for _ in range(levels):
        value = [value]
    return value


def _nested_mappings(levels: int) -> object:
    value: object = 1
    for _ in range(levels):
        value = {"k": value}
    return value


def test_mapping_helper_default_nesting_boundary() -> None:
    from eepythontools.collection_tools import (
        ExceededMaxNestingDepth,
        _mapping_contains_all_from_mapping,
    )

    ok, too_deep = _nested_mappings(9), _nested_mappings(10)
    assert _mapping_contains_all_from_mapping(ok, ok, None)  # type: ignore[arg-type]
    with pytest.raises(ExceededMaxNestingDepth):
        _mapping_contains_all_from_mapping(too_deep, too_deep, None)  # type: ignore[arg-type]


def test_iterable_helper_default_nesting_boundary() -> None:
    from eepythontools.collection_tools import (
        ExceededMaxNestingDepth,
        _iterable_contains_all_from_iterable,
    )

    ok, too_deep = _nested_lists(9), _nested_lists(10)
    assert _iterable_contains_all_from_iterable(ok, ok)  # type: ignore[arg-type]
    with pytest.raises(ExceededMaxNestingDepth):
        _iterable_contains_all_from_iterable(too_deep, too_deep)  # type: ignore[arg-type]


def test_is_in_list_default_nesting_boundary() -> None:
    from eepythontools.collection_tools import ExceededMaxNestingDepth, is_in_list

    ok, too_deep = _nested_lists(8), _nested_lists(9)
    assert is_in_list(ok, [ok])
    with pytest.raises(ExceededMaxNestingDepth):
        is_in_list(too_deep, [too_deep])


def test_later_matches_count_unless_the_first_must_match(monkeypatch) -> None:
    """The first equal item does not match, the second does: default is to go on."""
    from eepythontools import collection_tools

    def first_call_fails() -> object:
        answers = iter([False, True, True, True])
        return lambda *args, **kwargs: next(answers)

    monkeypatch.setattr(collection_tools, "contains_all_from", first_call_fails())
    assert collection_tools.is_in_list(1, [1, 1])
    monkeypatch.setattr(collection_tools, "contains_all_from", first_call_fails())
    assert not collection_tools.is_in_list(1, [1, 1], first_item_must_match=True)
    monkeypatch.setattr(collection_tools, "contains_all_from", first_call_fails())
    assert collection_tools._iterable_contains_all_from_iterable([1, 1], [1])


def test_contains_all_from_does_not_require_the_first_item_to_match_by_default(
    monkeypatch,
) -> None:
    from eepythontools import collection_tools

    seen: list[object] = []

    def spy(*args: object, **kwargs: object) -> bool:
        seen.append(kwargs["first_item_must_match"])
        return True

    monkeypatch.setattr(collection_tools, "_iterable_contains_all_from_iterable", spy)
    collection_tools.contains_all_from([1], [1])
    collection_tools.contains_all_from([1], [1], first_item_must_match=True)
    assert seen == [False, True]
