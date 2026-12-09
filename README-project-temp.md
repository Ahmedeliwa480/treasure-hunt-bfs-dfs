# Treasure Hunt - BFS vs DFS (Artificial Intelligence, IT412)

A player searches a grid for the treasure using two uninformed search algorithms.

## Setup (Python 3.9+)
    pip install -r requirements.txt

## Run
    python main.py                    # opens maps/0_design.txt
    python main.py maps/2_maze.txt    # test map
    python compare.py                 # results/comparison.csv + comparison.png
    python -m unittest                # tests

If `pip install pygame` fails on a very new Python version, use `pip install pygame-ce`.

## Buttons
Choose BFS or DFS, then Run Search. Also: Generate Map, Reset, Compare, Pause/Resume, Stop.
Colors: green = start, gold = treasure, black = wall, light blue = visited, dashed blue line = path.

## Files
| File | Content |
|---|---|
| search.py | BFS, DFS |
| grid.py | load / generate maps |
| gui.py, main.py | Pygame interface |
| compare.py | metrics and charts |
| assets/ | pictures used by the interface |
| test_search.py | tests |
| maps/ | `.` empty, `#` wall, `S` start, `T` treasure |

## Problem formulation
State: (row, col). Initial: S. Goal: T. Actions: Up, Down, Left, Right. Step cost: 1.

## Results
Execution time depends on the computer; see results/comparison.csv.

| Map | Path BFS / DFS | Expanded BFS / DFS | Max frontier BFS / DFS |
|---|---|---|---|
| 0_design | 13 / 13 | 32 / 31 | 4 / 7 |
| 1_open | 12 / 42 | 48 / 43 | 6 / 36 |
| 2_maze | 16 / 38 | 54 / 44 | 5 / 7 |
| 3_no_path | none | 21 / 21 | 5 / 12 |
| 4_large | 58 / 246 | 635 / 600 | 28 / 192 |
