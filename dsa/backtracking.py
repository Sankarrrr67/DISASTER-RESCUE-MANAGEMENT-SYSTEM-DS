class Backtracking:
    """
    Backtracking Algorithm for Alternative Evacuation Route Discovery.
    
    Problem:
      During floods, landslides, or structural collapses, primary roadways
      between triage zones and hospitals become blocked.
      The backtracking algorithm recursively navigates connected disaster zones,
      pruning blocked edges and dead ends, and backtracking to discover safe
      alternative evacuation corridors.
    
    Time Complexity: O(V!) worst-case without pruning; effectively O(V + E) on sparse planar road maps.
    Space Complexity: O(V) for the recursion call stack and path tracking.
    """

    @classmethod
    def _normalize_blocked(cls, blocked_roads):
        """Converts blocked road pairs into normalized bidirectional set."""
        normalized = set()
        if not blocked_roads:
            return normalized

        for item in blocked_roads:
            if isinstance(item, (tuple, list)) and len(item) >= 2:
                u, v = str(item[0]).strip(), str(item[1]).strip()
                normalized.add((u, v))
                normalized.add((v, u))
        return normalized

    @classmethod
    def find_route(cls, graph, start, destination, blocked_roads=None):
        """
        Finds a single valid alternative route from start to destination
        while avoiding all blocked corridors.
        
        Returns:
          list of location names representing the route, or None if unreachable.
        """
        # Handle dict or Graph instance
        adj = graph.adjacency_list if hasattr(graph, "adjacency_list") else graph
        if not adj or start not in adj or destination not in adj:
            return None

        if start == destination:
            return [start]

        blocked = cls._normalize_blocked(blocked_roads)
        visited = set()
        path = []

        def explore(curr):
            path.append(curr)
            visited.add(curr)

            if curr == destination:
                return True

            for neighbour in adj.get(curr, []):
                road = (curr, neighbour)
                if neighbour not in visited and road not in blocked:
                    if explore(neighbour):
                        return True

            # Backtrack step: Dead end reached; undo choice
            path.pop()
            visited.remove(curr)
            return False

        if explore(start):
            return path
        return None

    @classmethod
    def find_all_routes(cls, graph, start, destination, blocked_roads=None, max_routes=8):
        """
        Finds all alternative safe routes between start and destination,
        sorted from shortest to longest hop count.
        """
        adj = graph.adjacency_list if hasattr(graph, "adjacency_list") else graph
        if not adj or start not in adj or destination not in adj:
            return []

        blocked = cls._normalize_blocked(blocked_roads)
        visited = set()
        path = []
        all_routes = []

        def explore(curr):
            if len(all_routes) >= max_routes:
                return

            path.append(curr)
            visited.add(curr)

            if curr == destination:
                all_routes.append(list(path))
            else:
                for neighbour in adj.get(curr, []):
                    road = (curr, neighbour)
                    if neighbour not in visited and road not in blocked:
                        explore(neighbour)

            # Backtrack
            path.pop()
            visited.remove(curr)

        explore(start)
        all_routes.sort(key=len)
        return all_routes

    @classmethod
    def find_route_with_trace(cls, graph, start, destination, blocked_roads=None):
        """
        Executes backtracking search while recording a step-by-step audit log
        demonstrating choice points, blocked corridor pruning, and backtracking events.
        """
        adj = graph.adjacency_list if hasattr(graph, "adjacency_list") else graph
        if not adj or start not in adj or destination not in adj:
            return {
                "route": None,
                "found": False,
                "trace": [f"Invalid start '{start}' or destination '{destination}' (not in network)."]
            }

        blocked = cls._normalize_blocked(blocked_roads)
        visited = set()
        path = []
        trace = []

        def explore(curr, depth=0):
            indent = "  " * depth
            path.append(curr)
            visited.add(curr)
            trace.append(f"{indent}--> Visit [{curr}] (Current path: {' -> '.join(path)})")

            if curr == destination:
                trace.append(f"{indent}*** Destination [{destination}] Reached Successfully! ***")
                return True

            for neighbour in adj.get(curr, []):
                road = (curr, neighbour)
                if road in blocked:
                    trace.append(f"{indent} [!] Pruned blocked road: {curr} <-> {neighbour}")
                    continue
                if neighbour in visited:
                    trace.append(f"{indent} [x] Skip visited vertex: {neighbour} (prevent cycle)")
                    continue

                if explore(neighbour, depth + 1):
                    return True

            # Backtrack
            trace.append(f"{indent}<-- Backtracking from [{curr}] (Dead end or all branches explored)")
            path.pop()
            visited.remove(curr)
            return False

        found = explore(start)
        return {
            "route": path if found else None,
            "found": found,
            "trace": trace
        }
