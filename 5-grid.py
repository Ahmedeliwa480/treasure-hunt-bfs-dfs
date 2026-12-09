"""Creating, loading and saving maps."""
import random

EMPTY, WALL, START, GOAL = ".", "#", "S", "T"


def find(grid, symbol):
    for r, row in enumerate(grid):
        for c, cell in enumerate(row):
            if cell == symbol:
                return (r, c)
    raise ValueError(f"Map has no '{symbol}' cell")


def load_map(path):
    with open(path, encoding="utf-8") as f:
        grid = [line.strip() for line in f if line.strip()]
    if not grid or any(len(row) != len(grid[0]) for row in grid):
        raise ValueError(f"{path}: all rows must have the same length")
    if any(cell not in (EMPTY, WALL, START, GOAL) for row in grid for cell in row):
        raise ValueError(f"{path}: allowed symbols are . # S T")
    if sum(row.count(START) for row in grid) != 1 or sum(row.count(GOAL) for row in grid) != 1:
        raise ValueError(f"{path}: the map needs exactly one S and one T")
    return grid


def generate_map(rows=15, cols=20, wall_ratio=0.25, seed=None):
    """Random map that is guaranteed to have a solution."""
    from search import bfs  # local import avoids a circular import

    rng = random.Random(seed)
    start, goal = (0, 0), (rows - 1, cols - 1)
    while True:
        cells = [[WALL if rng.random() < wall_ratio else EMPTY for _ in range(cols)]
                 for _ in range(rows)]
        cells[start[0]][start[1]] = START
        cells[goal[0]][goal[1]] = GOAL
        grid = ["".join(row) for row in cells]
        if bfs(grid, start, goal).found:
            return grid
