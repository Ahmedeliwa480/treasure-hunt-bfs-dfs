"""Uninformed search algorithms: BFS and DFS."""
from collections import deque
from dataclasses import dataclass

from grid import WALL

MOVES = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # Up, Down, Left, Right


@dataclass
class SearchResult:
    path: list          # cells from start to goal, empty if there is no path
    explored: list      # cells in the order they were expanded
    max_frontier: int   # largest size reached by the queue / stack

    @property
    def found(self):
        return bool(self.path)

    @property
    def path_length(self):
        return len(self.path) - 1 if self.path else None


def neighbors(grid, state):
    r, c = state
    for dr, dc in MOVES:
        nr, nc = r + dr, c + dc
        if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and grid[nr][nc] != WALL:
            yield (nr, nc)


def build_path(parent, node):
    path = []
    while node is not None:
        path.append(node)
        node = parent[node]
    return path[::-1]


def bfs(grid, start, goal):
    frontier = deque([start])           # Queue (FIFO)
    parent = {start: None}
    explored, max_frontier = [], 1
    while frontier:
        current = frontier.popleft()
        explored.append(current)
        if current == goal:
            return SearchResult(build_path(parent, current), explored, max_frontier)
        for nxt in neighbors(grid, current):
            if nxt not in parent:
                parent[nxt] = current
                frontier.append(nxt)
        max_frontier = max(max_frontier, len(frontier))
    return SearchResult([], explored, max_frontier)


def dfs(grid, start, goal):
    frontier = [start]                  # Stack (LIFO)
    parent = {start: None}
    visited, explored, max_frontier = set(), [], 1
    while frontier:
        current = frontier.pop()
        if current in visited:
            continue
        visited.add(current)
        explored.append(current)
        if current == goal:
            return SearchResult(build_path(parent, current), explored, max_frontier)
        # reversed, so that "Up" is tried first
        for nxt in reversed(list(neighbors(grid, current))):
            if nxt not in visited:
                parent[nxt] = current
                frontier.append(nxt)
        max_frontier = max(max_frontier, len(frontier))
    return SearchResult([], explored, max_frontier)


ALGORITHMS = {"BFS": bfs, "DFS": dfs}
