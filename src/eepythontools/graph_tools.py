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
    """Direction of a GraphConnection: outgoing=1, incoming=2, bidirectional=3."""

    outgoing = 1
    incoming = 2
    bidirectional = 3


class GraphConnection:
    """A connection from a GraphNode to a neighbor, with optional attributes."""

    graph_neighbor: "GraphNode"
    direction: Direction | None
    distance: float | None
    capacity: float | None
    latency: float | None
    weight: float | None
    cost: float | None

    def __init__(self, neighbor: "GraphNode") -> None:
        """Connect to neighbor; direction and all weights start as None."""
        self.graph_neighbor = neighbor
        self.direction = None
        self.distance = None
        self.capacity = None
        self.latency = None
        self.weight = None
        self.cost = None

    def __eq__(self, other: object) -> bool:
        """Equal to another GraphConnection with the identical (is) neighbor."""
        if isinstance(other, GraphConnection):
            return self.graph_neighbor is other.graph_neighbor
        return False


class GraphNode:
    """A node of a Graph, holding its outgoing GraphConnections in edge."""

    graph: "Graph"
    node_id: PositiveInt
    edge: list[GraphConnection]

    def __init__(self, graph: "Graph") -> None:
        """Create a node in graph with the graph's next node_id and no edges."""
        self.graph = graph
        self.node_id = self.graph.get_new_node_id()
        self.edge = []

    def __eq__(self, other: object) -> bool:
        """Equal to a GraphNode of the same graph with the same node_id."""
        if isinstance(other, GraphNode):
            return self.graph is other.graph and self.node_id == other.node_id
        return False

    def has_graph_neighbor(self, neighbor: "GraphNode") -> bool:
        """Whether this node has at least one connection to neighbor (by identity)."""
        return any(connection.graph_neighbor is neighbor for connection in self.edge)

    def get_neighbors_with_attribute(self, attribute: Any) -> list["GraphNode"]:
        """Neighbors (one per connection) that have an attribute of that name."""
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
        """
        Add a connection to neighbor.

        :raises GraphNodeDuplicationError: If already connected and the graph
            does not allow duplication.
        :raises GraphNodePermissionDeniedError: If the graph requires permission
            to add and neighbor refuses.
        """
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
        """
        Remove the connection(s) to neighbor: all of them, or only the first if
        remove_all is False.

        :raises GraphNeighborDoesNotExistError: If not connected to neighbor.
        :raises GraphNodePermissionDeniedError: If the graph requires permission
            to remove and neighbor refuses.
        """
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
    """A graph; its flags control duplicate connections and node permissions."""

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
        """Create an empty graph; all three flags default to False."""
        self.graph_duplication_allowed = graph_duplication_allowed
        self.nodes_need_permission_to_add = nodes_need_permission_to_add
        self.nodes_need_permission_to_remove = nodes_need_permission_to_remove
        self.highest_node_id = 0

    def get_new_node_id(self) -> PositiveInt:
        """Return the next node id: 1, then 2, and so on."""
        self.highest_node_id += 1
        return self.highest_node_id
