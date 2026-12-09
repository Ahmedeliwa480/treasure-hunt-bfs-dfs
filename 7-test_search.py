"""Run:  python -m unittest"""
import unittest

from grid import GOAL, START, WALL, find, generate_map
from search import ALGORITHMS, bfs, dfs


def solve(algorithm, grid):
    return algorithm(grid, find(grid, START), find(grid, GOAL))


class SearchTests(unittest.TestCase):
    def assert_valid_path(self, grid, path):
        self.assertEqual(path[0], find(grid, START))
        self.assertEqual(path[-1], find(grid, GOAL))
        for (r1, c1), (r2, c2) in zip(path, path[1:]):
            self.assertEqual(abs(r1 - r2) + abs(c1 - c2), 1)
            self.assertNotEqual(grid[r2][c2], WALL)

    def test_adjacent_goal(self):
        for algorithm in ALGORITHMS.values():
            self.assertEqual(solve(algorithm, ["ST"]).path_length, 1)

    def test_blocked_goal(self):
        for algorithm in ALGORITHMS.values():
            self.assertFalse(solve(algorithm, ["S.#T", "..#."]).found)

    def test_random_maps(self):
        for seed in range(300):
            grid = generate_map(seed=seed)
            shortest, deep = solve(bfs, grid), solve(dfs, grid)
            self.assert_valid_path(grid, shortest.path)
            self.assert_valid_path(grid, deep.path)
            self.assertLessEqual(shortest.path_length, deep.path_length)


if __name__ == "__main__":
    unittest.main()
