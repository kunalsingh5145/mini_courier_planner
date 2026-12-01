"""Phase 4: correctness checks, runtime measurements and charts."""
import os
import random
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from courier.datagen import (make_graph, make_parcels, save_parcels, save_graph)
from courier.sorting import merge_sort, insertion_sort, bubble_sort, priority_key
from courier.knapsack import knapsack
from courier.graph import dijkstra, build_distance_matrix, nearest_neighbor_tour, DEPOT
from courier.planner import plan

os.makedirs("results", exist_ok=True)


def timeit(fn, repeats=3):
    best = float("inf")
    for _ in range(repeats):
        t = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t)
    return best


def line_chart(x, series, title, xlabel, fname, logy=False):
    plt.figure(figsize=(7, 4.5))
    for label, ys in series.items():
        plt.plot(x, ys, marker="o", label=label)
    plt.title(title); plt.xlabel(xlabel); plt.ylabel("time (seconds)")
    if logy:
        plt.yscale("log")
    plt.grid(True, alpha=0.3); plt.legend(); plt.tight_layout()
    plt.savefig(f"results/{fname}", dpi=130); plt.close()


def main():
    lines = []
    out = lambda s="": (print(s), lines.append(s))

    # ---- 1. Sorting algorithms -------------------------------------------
    out("1) SORTING COMPARISON (time in seconds, best of 3)")
    sizes = [100, 500, 1000, 2000, 4000]
    s_series = {"Merge sort": [], "Insertion sort": [], "Bubble sort": []}
    out(f"{'n':>6}{'merge':>12}{'insertion':>12}{'bubble':>12}")
    for n in sizes:
        data = make_parcels(n, 50, seed=n)
        row = []
        for name, fn in (("Merge sort", merge_sort), ("Insertion sort", insertion_sort),
                         ("Bubble sort", bubble_sort)):
            t = timeit(lambda: fn(data, key=priority_key), repeats=2)
            s_series[name].append(t); row.append(t)
        out(f"{n:>6}{row[0]:>12.5f}{row[1]:>12.5f}{row[2]:>12.5f}")
    line_chart(sizes, s_series, "Sorting runtime vs number of parcels",
               "number of parcels", "chart_sorting.png")

    # ---- 2. Knapsack ------------------------------------------------------
    out("\n2) KNAPSACK DP (capacity = 100 kg, varying parcels)")
    ks_sizes = [50, 100, 200, 400, 800]
    ks_times = []
    for n in ks_sizes:
        data = make_parcels(n, 50, seed=n)
        t = timeit(lambda: knapsack(data, 100), repeats=2)
        ks_times.append(t)
        out(f"  n={n:>4}  time={t:.5f}s")
    line_chart(ks_sizes, {"Knapsack DP": ks_times},
               "Knapsack runtime vs number of parcels (W=100)",
               "number of parcels", "chart_knapsack.png")

    # ---- 3. Dijkstra + TSP -----------------------------------------------
    out("\n3) DIJKSTRA (single source) and NEAREST-NEIGHBOR TSP")
    g_sizes = [100, 500, 1000, 2000, 4000]
    dj, tsp = [], []
    out(f"{'nodes':>6}{'dijkstra':>12}{'NN-TSP(40 stops)':>20}")
    for n in g_sizes:
        g = make_graph(n, seed=n)
        d = timeit(lambda: dijkstra(g, 0))
        stops = [DEPOT] + random.Random(n).sample(range(1, n), 40)
        dist, _ = build_distance_matrix(g, stops)
        t = timeit(lambda: nearest_neighbor_tour(dist, stops))
        dj.append(d); tsp.append(t)
        out(f"{n:>6}{d:>12.5f}{t:>20.6f}")
    line_chart(g_sizes, {"Dijkstra (1 source)": dj, "Nearest-neighbor TSP (40 stops)": tsp},
               "Graph algorithm runtime vs graph size", "number of nodes",
               "chart_graph.png", logy=True)

    # ---- 4. Whole pipeline: small vs large -------------------------------
    out("\n4) END-TO-END PIPELINE: runtime of each major step")
    cases = [("Small", 12, 10, 30), ("Medium", 500, 300, 150), ("Large", 3000, 2000, 300)]
    steps = ["sorting", "knapsack", "dijkstra", "tsp"]
    stacked = {s: [] for s in steps}
    out(f"{'case':<8}{'parcels':>8}{'nodes':>7}{'cap':>6}" + "".join(f"{s:>11}" for s in steps)
        + f"{'total':>10}")
    for label, np_, nn, cap in cases:
        g = make_graph(nn, seed=7)
        ps = make_parcels(np_, nn, seed=7)
        if label == "Large":
            save_parcels(ps, "data/large_parcels.csv"); save_graph(g, "data/large_graph.csv")
        r = plan(ps, g, cap)
        for s in steps:
            stacked[s].append(r["timings"][s])
        out(f"{label:<8}{np_:>8}{nn:>7}{cap:>6}"
            + "".join(f"{r['timings'][s]:>11.5f}" for s in steps)
            + f"{sum(r['timings'].values()):>10.5f}")
    plt.figure(figsize=(7, 4.5))
    bottom = [0] * len(cases)
    for s in steps:
        plt.bar([c[0] for c in cases], stacked[s], bottom=bottom, label=s)
        bottom = [b + v for b, v in zip(bottom, stacked[s])]
    plt.title("Pipeline runtime by step"); plt.ylabel("time (seconds)")
    plt.legend(); plt.tight_layout(); plt.savefig("results/chart_pipeline.png", dpi=130)
    plt.close()

    with open("results/benchmark_output.txt", "w") as f:
        f.write("\n".join(lines) + "\n")
    out("\nCharts saved in results/")


if __name__ == "__main__":
    main()
