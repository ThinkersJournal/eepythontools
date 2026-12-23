"""Tools relating to graphs."""

from enum import Enum
from typing import Any

from pydantic import PositiveInt


class GraphError(Exception):
    """Generic error with a Graph."""


class GraphNodeDuplicationError(GraphError):
    """GraphNode duplication is disabled.  Duplicate can't be added."""


class GraphNeighborDoesNotExistError(GraphError):
    """Graph neighbor does not exist."""


class GraphNodePermissionDeniedError(GraphError):
    """Graph node refused to give permission."""


class Direction(Enum):
    outgoing = 1
    incoming = 2
    bidirectional = 3


class GraphConnection:
    graph_neighbor: "GraphNode"
    direction: Direction | None
    distance: float | None
    capacity: float | None
    latency: float | None
    weight: float | None
    cost: float | None

    def __init__(self, neighbor: "GraphNode") -> None:
        self.graph_neighbor = neighbor
        self.direction = None
        self.distance = None
        self.capacity = None
        self.latency = None
        self.weight = None
        self.cost = None

    def __eq__(self, other: object) -> bool:
        if isinstance(other, GraphConnection):
            return self.graph_neighbor is other.graph_neighbor
        return False


class GraphNode:
    graph: "Graph"
    node_id: PositiveInt
    edge: list[GraphConnection]

    def __init__(self, graph: "Graph") -> None:
        self.graph = graph
        self.node_id = self.graph.get_new_node_id()
        self.edge = []

    def __eq__(self, other: object) -> bool:
        if isinstance(other, GraphNode):
            return self.graph is other.graph and self.node_id == other.node_id
        return False

    def has_graph_neighbor(self, neighbor: "GraphNode") -> bool:
        return any(connection.graph_neighbor is neighbor for connection in self.edge)

    def get_neighbors_with_attribute(self, attribute: Any) -> list["GraphNode"]:
        matching_neighbors: list[GraphNode] = []
        for connection in self.edge:
            if attribute in dir(connection.graph_neighbor):
                matching_neighbors.append(connection.graph_neighbor)
        return matching_neighbors

    def request_to_add_graph_neighbor(self, neighbor: "GraphNode") -> bool:
        """Whether this node lets neighbor add it. Override to refuse."""
        return True

    def request_to_remove_graph_neighbor(self, neighbor: "GraphNode") -> bool:
        """Whether this node lets neighbor remove it. Override to refuse."""
        return True

    def add_graph_neighbor(self, neighbor: "GraphNode") -> None:
        if (
            self.has_graph_neighbor(neighbor)
            and not self.graph.graph_duplication_allowed
        ):
            raise GraphNodeDuplicationError
        if (
            self.graph.nodes_need_permission_to_add
            and not neighbor.request_to_add_graph_neighbor(self)
        ):
            raise GraphNodePermissionDeniedError
        self.edge.append(GraphConnection(neighbor))

    def remove_graph_neighbor(
        self, neighbor: "GraphNode", remove_all: bool = True
    ) -> None:
        if not self.has_graph_neighbor(neighbor):
            raise GraphNeighborDoesNotExistError
        if (
            self.graph.nodes_need_permission_to_remove
            and not neighbor.request_to_remove_graph_neighbor(self)
        ):
            raise GraphNodePermissionDeniedError
        for connection in list(self.edge):
            if connection.graph_neighbor is neighbor:
                self.edge.remove(connection)
                if not remove_all:
                    return


class Graph:
    graph_duplication_allowed: bool
    nodes_need_permission_to_add: bool
    nodes_need_permission_to_remove: bool
    highest_node_id: PositiveInt

    def __init__(
        self,
        graph_duplication_allowed: bool = False,
        nodes_need_permission_to_add: bool = False,
        nodes_need_permission_to_remove: bool = False,
    ) -> None:
        self.graph_duplication_allowed = graph_duplication_allowed
        self.nodes_need_permission_to_add = nodes_need_permission_to_add
        self.nodes_need_permission_to_remove = nodes_need_permission_to_remove
        self.highest_node_id = 0

    def get_new_node_id(self) -> PositiveInt:
        self.highest_node_id += 1
        return self.highest_node_id
