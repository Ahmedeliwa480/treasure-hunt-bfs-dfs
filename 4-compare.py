"""Measure both algorithms and draw the comparison chart.

Run:  python compare.py      (writes results/comparison.csv and comparison.png)
"""
import csv
import time
from pathlib import Path

from grid import GOAL, START, find, load_map
from search import ALGORITHMS

ROOT = Path(__file__).parent
METRICS = [("path_length", "Path Length"), ("expanded", "Expanded Nodes"),
           ("max_frontier", "Maximum Frontier"), ("time_ms", "Time (ms)")]


def measure(grid, repeats=200):
    start, goal = find(grid, START), find(grid, GOAL)
    rows = []
    for name, algorithm in ALGORITHMS.items():
        result = algorithm(grid, start, goal)
        t0 = time.perf_counter()
        for _ in range(repeats):
            algorithm(grid, start, goal)
        elapsed = (time.perf_counter() - t0) / repeats * 1000
        rows.append({"algorithm": name, "found": result.found,
                     "path_length": result.path_length,
                     "expanded": len(result.explored),
                     "max_frontier": result.max_frontier,
                     "time_ms": round(elapsed, 4)})
    return rows


def plot(results, output):
    """results: {map name: rows returned by measure()}"""
    import matplotlib
    matplotlib.use("Agg")  # draw to a file, no extra window
    import matplotlib.pyplot as plt

    names = list(results)
    fig, axes = plt.subplots(2, 2, figsize=(10, 7))
    for ax, (key, title) in zip(axes.flat, METRICS):
        for i, algorithm in enumerate(ALGORITHMS):
            values = [results[n][i][key] or 0 for n in names]  # 0 = no path
            ax.bar([x + (i - 0.5) * 0.38 for x in range(len(names))],
                   values, width=0.38, label=algorithm)
        ax.set_title(title)
        ax.set_xticks(range(len(names)), names, rotation=20, ha="right")
        ax.legend()
    fig.tight_layout()
    output.parent.mkdir(exist_ok=True)
    fig.savefig(output, dpi=100)
    plt.close(fig)


def main():
    results = {p.stem: measure(load_map(p)) for p in sorted((ROOT / "maps").glob("*.txt"))}
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    with open(out / "comparison.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["map", "algorithm", "found"] + [k for k, _ in METRICS])
        writer.writeheader()
        for name, rows in results.items():
            for row in rows:
                writer.writerow({"map": name, **row})
                print(name, row)
    plot(results, out / "comparison.png")


if __name__ == "__main__":
    main()
