"""Tools relating to graphs."""

from typing import Any, List, Union
from enum import Enum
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
    direction: Union[Direction, None]
    distance: Union[float, None]
    capacity: Union[float, None]
    latency: Union[float, None]
    weight: Union[float, None]
    cost: Union[float, None]

    def __init__(self, neighbor: "GraphNode") -> None:
        self.graph_neighbor = neighbor

    def __eq__(self, other: object) -> bool:
        if isinstance(other, GraphConnection):
            return self.graph_neighbor is other.graph_neighbor
        return False


class GraphNode:
    graph: "Graph"
    node_id: PositiveInt
    edge: List[GraphConnection]

    def __init__(self, graph: "Graph") -> None:
        self.graph = graph
        self.node_id = self.graph.get_new_node_id()

    def __eq__(self, other: object) -> bool:
        if isinstance(other, GraphNode):
            return self.node_id is other.node_id
        return False

    def has_graph_neighbor(self, neighbor: "GraphNode") -> bool:
        return any(connection.graph_neighbor is neighbor for connection in self.edge)

    def get_neighbors_with_attribute(self, attribute: Any) -> List["GraphNode"]:
        matching_neighbors: List[GraphNode] = []
        for connection in self.edge:
            if attribute in dir(connection.graph_neighbor):
                matching_neighbors.append(connection.graph_neighbor)
        return matching_neighbors

    def request_to_add_graph_neighbor(self, neighbor: "GraphNode") -> bool:
        self.add_graph_neighbor(neighbor)
        return True

    def request_to_remove_graph_neighbor(self, neighbor: "GraphNode") -> bool:
        self.remove_graph_neighbor(neighbor)
        return True

    def add_graph_neighbor(self, neighbor: "GraphNode") -> None:
        if (
            self.has_graph_neighbor(neighbor)
            and not self.graph.graph_duplication_allowed
        ):
            raise GraphNodeDuplicationError
        if (
            self.graph.nodes_need_permission_to_add
            and neighbor.request_to_add_graph_neighbor(self)
        ):
            self.edge.append(GraphConnection(neighbor))

    def remove_graph_neighbor(
        self, neighbor: "GraphNode", remove_all: bool = True
    ) -> None:
        if not self.has_graph_neighbor(neighbor):
            raise GraphNeighborDoesNotExistError
        if self.graph.nodes_need_permission_to_remove:
            if not neighbor.request_to_remove_graph_neighbor(self):
                raise GraphNodePermissionDeniedError
            for connection in self.edge:
                if connection.graph_neighbor is neighbor:
                    self.edge.remove(connection)


class Graph:
    graph_duplication_allowed: bool
    nodes_need_permission_to_add: bool
    nodes_need_permission_to_remove: bool
    highest_node_id: PositiveInt

    def __init__(self, graph_duplication_allowed: bool = False) -> None:
        self.graph_duplication_allowed = graph_duplication_allowed

    def get_new_node_id(self) -> PositiveInt:
        if not self.highest_node_id:
            self.highest_node_id = 0
        self.highest_node_id += 1
        return self.highest_node_id
