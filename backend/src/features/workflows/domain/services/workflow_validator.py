"""Workflow structure validator domain service."""

from collections import defaultdict
from typing import Optional

from ..entities.workflow import Workflow


class WorkflowValidationError(Exception):
    """Raised when workflow structure is invalid."""
    pass


class WorkflowValidator:
    """
    Validates workflow graph structure.

    Checks:
    - Cycles in the graph
    - Orphan nodes (unreachable or dead-end, except start/end)
    - Multiple start nodes
    - Multiple end nodes
    - Unreachable end nodes
    - Start nodes without outgoing edges
    - End nodes without incoming edges
    """

    def validate(self, workflow: Workflow, raise_on_error: bool = False) -> list[str]:
        """
        Validate workflow structure and return list of errors.

        Args:
            workflow: Workflow entity to validate
            raise_on_error: If True, raises WorkflowValidationError on first error

        Returns:
            List of validation error messages (empty if valid)
        """
        errors = []
        nodes = workflow.nodes
        edges = workflow.edges

        if not nodes:
            return errors  # empty workflow is valid

        node_ids = {n["id"] for n in nodes}
        node_types = {n["id"]: n.get("type", "") for n in nodes}

        # Build adjacency list
        adjacency: dict[str, list[str]] = defaultdict(list)
        reverse_adj: dict[str, list[str]] = defaultdict(list)
        for edge in edges:
            src = edge.get("source")
            tgt = edge.get("target")
            if src in node_ids and tgt in node_ids:
                adjacency[src].append(tgt)
                reverse_adj[tgt].append(src)

        # 1. Multiple start nodes
        start_nodes = [nid for nid, t in node_types.items() if t == "start"]
        if len(start_nodes) > 1:
            errors.append(f"Multiple start nodes found: {start_nodes}")

        # 2. Multiple end nodes
        end_nodes = [nid for nid, t in node_types.items() if t == "end"]
        if len(end_nodes) > 1:
            errors.append(f"Multiple end nodes found: {end_nodes}")

        # 3. Cycles (DFS)
        if cycle := self._detect_cycle(adjacency, node_ids):
            errors.append(f"Cycle detected in workflow: {' -> '.join(cycle)}")

        # 4. Orphan nodes (no incoming and no outgoing)
        for nid in node_ids:
            if node_types.get(nid) in ("start", "end"):
                continue
            out_count = len(adjacency[nid])
            in_count = len(reverse_adj[nid])
            if out_count == 0 and in_count == 0:
                errors.append(f"Orphan node '{nid}' has no connections")

        # 5. Start node without outgoing edges
        for nid in start_nodes:
            if not adjacency[nid]:
                errors.append(f"Start node '{nid}' has no outgoing edges")

        # 6. End node without incoming edges
        for nid in end_nodes:
            if not reverse_adj[nid]:
                errors.append(f"End node '{nid}' has no incoming edges")

        # 7. Unreachable nodes from any start node
        reachable = set()
        for start in start_nodes:
            reachable |= self._reachable_from(start, adjacency)
        unreachable = node_ids - reachable
        # Exclude nodes that might be valid entry points for disconnected subgraphs
        # But flag them if they are not start nodes and have no incoming edges
        for nid in unreachable:
            if node_types.get(nid) != "start":
                errors.append(f"Node '{nid}' is unreachable from any start node")

        if raise_on_error and errors:
            raise WorkflowValidationError(errors[0])

        return errors

    @staticmethod
    def _detect_cycle(
        adjacency: dict[str, list[str]], node_ids: set[str]
    ) -> Optional[list[str]]:
        """
        Detect cycle using DFS. Returns the cycle path if found.
        """
        WHITE, GRAY, BLACK = 0, 1, 2
        color = {nid: WHITE for nid in node_ids}

        def dfs(node: str, path: list[str]) -> Optional[list[str]]:
            color[node] = GRAY
            for neighbor in adjacency.get(node, []):
                if neighbor not in node_ids:
                    continue
                if color[neighbor] == GRAY:
                    # Cycle found, reconstruct path
                    cycle_start = path.index(neighbor)
                    return path[cycle_start:] + [neighbor]
                if color[neighbor] == WHITE:
                    result = dfs(neighbor, path + [neighbor])
                    if result:
                        return result
            color[node] = BLACK
            return None

        for nid in node_ids:
            if color[nid] == WHITE:
                result = dfs(nid, [nid])
                if result:
                    return result
        return None

    @staticmethod
    def _reachable_from(start: str, adjacency: dict[str, list[str]]) -> set[str]:
        """Return all node IDs reachable from start via BFS/DFS."""
        visited = set()
        stack = [start]
        while stack:
            node = stack.pop()
            if node in visited:
                continue
            visited.add(node)
            for neighbor in adjacency.get(node, []):
                if neighbor not in visited:
                    stack.append(neighbor)
        return visited
