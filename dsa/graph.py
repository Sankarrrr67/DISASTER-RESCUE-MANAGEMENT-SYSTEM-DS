from collections import deque
from dsa.queue import Queue


class Graph:
    """
    Undirected Graph represented by an adjacency list for Disaster Zones,
    Rescue Command Posts, Relief Evacuation Camps, and Hospitals.
    Supports weighted road connections (distances in km) and Breadth-First (BFS)
    and Depth-First (DFS) traversals.
    """
    def __init__(self):
        # Maps vertex -> list of neighbour vertex names
        self.adjacency_list = {}
        # Maps (u, v) -> distance in km
        self.weights = {}
        # Vertex metadata: category (e.g., 'Disaster Zone', 'Hospital', 'Command Post')
        self.vertex_types = {}

    def add_location(self, location, location_type="Disaster Zone"):
        """
        Add a vertex (location) to the graph.
        """
        if location not in self.adjacency_list:
            self.adjacency_list[location] = []
            self.vertex_types[location] = location_type

    def add_road(self, location1, location2, distance_km=5.0):
        """
        Add an undirected weighted edge (road) connecting two locations.
        """
        self.add_location(location1)
        self.add_location(location2)

        if location2 not in self.adjacency_list[location1]:
            self.adjacency_list[location1].append(location2)
        if location1 not in self.adjacency_list[location2]:
            self.adjacency_list[location2].append(location1)

        self.weights[(location1, location2)] = float(distance_km)
        self.weights[(location2, location1)] = float(distance_km)

    def get_distance(self, location1, location2):
        """Return the distance of a direct road between two locations, or None."""
        return self.weights.get((location1, location2))

    def bfs(self, start):
        """
        Breadth-First Search (BFS) traversal starting at vertex `start`.
        Uses a FIFO Queue to visit neighbouring vertices level by level.
        Avoids infinite loops and redundant work via visited set.
        Time Complexity: O(V + E)
        """
        if start not in self.adjacency_list:
            return []

        visited = {start}
        traversal_order = []
        queue = Queue()
        queue.enqueue(start)

        while not queue.is_empty():
            curr = queue.dequeue()
            traversal_order.append(curr)

            for neighbour in self.adjacency_list.get(curr, []):
                if neighbour not in visited:
                    visited.add(neighbour)
                    queue.enqueue(neighbour)

        return traversal_order

    def dfs(self, start):
        """
        Depth-First Search (DFS) traversal starting at vertex `start`.
        Uses recursive backtracking to explore along each branch as deeply
        as possible before backtracking.
        Avoids cycles via visited set tracking.
        Time Complexity: O(V + E)
        """
        if start not in self.adjacency_list:
            return []

        visited = set()
        traversal_order = []

        def explore(curr):
            visited.add(curr)
            traversal_order.append(curr)
            for neighbour in self.adjacency_list.get(curr, []):
                if neighbour not in visited:
                    explore(neighbour)

        explore(start)
        return traversal_order

    def find_shortest_hop_path(self, start, destination):
        """
        BFS to find the shortest route in terms of number of road hops.
        Returns a list of location vertices representing the path.
        """
        if start not in self.adjacency_list or destination not in self.adjacency_list:
            return None
        if start == destination:
            return [start]

        visited = {start}
        queue = deque([(start, [start])])

        while queue:
            current, path = queue.popleft()
            for neighbour in self.adjacency_list.get(current, []):
                if neighbour == destination:
                    return path + [neighbour]
                if neighbour not in visited:
                    visited.add(neighbour)
                    queue.append((neighbour, path + [neighbour]))
        return None

    def get_roads(self):
        """Return unique undirected roads with distances."""
        roads = []
        seen = set()
        for (u, v), dist in self.weights.items():
            edge_key = tuple(sorted([u, v]))
            if edge_key not in seen:
                seen.add(edge_key)
                roads.append({
                    "from": u,
                    "to": v,
                    "distance_km": dist,
                    "from_type": self.vertex_types.get(u, "Zone"),
                    "to_type": self.vertex_types.get(v, "Zone")
                })
        return roads
