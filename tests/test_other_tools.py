from datetime import timedelta

import pytest

from eepythontools import graph_tools, unicode_tools
from eepythontools.date_time_tools import TimeOut
from eepythontools.iterable_tools import remove_from_iterable
from eepythontools.network_tools.generic_pubsub import Publisher


def test_remove_from_iterable():
    assert remove_from_iterable([1, 2, 3, 2], iter([2])) == [1, 3]
    assert remove_from_iterable([1], [1]) is None


def test_time_out():
    timer = TimeOut(None, None, timedelta(hours=1))
    assert not timer.isexpired()
    assert timedelta() < timer.time_remaining() <= timedelta(hours=1)
    assert TimeOut("2000-01-01T00:00:00+00:00", None, timedelta(1)).isexpired()


def test_compare_caseless():
    assert unicode_tools.compare_caseless("Stra\u00dfe", "STRASSE")


def test_graph():
    graph = graph_tools.Graph(
        nodes_need_permission_to_add=True, nodes_need_permission_to_remove=True
    )
    a, b = graph_tools.GraphNode(graph), graph_tools.GraphNode(graph)
    assert a != b
    a.add_graph_neighbor(b)
    assert a.has_graph_neighbor(b) and not b.has_graph_neighbor(a)
    with pytest.raises(graph_tools.GraphNodeDuplicationError):
        a.add_graph_neighbor(b)
    a.remove_graph_neighbor(b)
    assert not a.has_graph_neighbor(b)


def test_publisher():
    publisher, other = Publisher(), Publisher()
    publisher.add_subscriber("news", "one", lambda buffer: True)
    publisher.publish("news", 1)
    assert list(publisher.subscribers["news"]["one"]) == [{"data": 1}]
    assert other.subscribers == {}
    publisher.publish("nobody-listens", 1)
    publisher.remove_subscription("news")
    assert publisher.subscribers == {}


def test_publish_that_fills_a_buffer_raises_after_delivering():
    publisher = Publisher(exception_on_buffer_full=True)
    for name in ("one", "two"):
        publisher.add_subscriber("news", name, lambda buffer: True, buffer_size=1)
    with pytest.raises(BufferError):
        publisher.publish("news", 1)
    assert [list(b) for b in publisher.subscribers["news"].values()] == [[{"data": 1}]] * 2
