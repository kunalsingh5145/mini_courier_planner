"""Mini-Courier Planner - command-line demo.

Usage:
    python main.py                                  # small sample dataset
    python main.py --parcels data/large_parcels.csv --graph data/large_graph.csv --capacity 200
"""
import argparse
from courier.models import load_parcels, load_graph, load_nodes
from courier.planner import plan
from courier.graph import optimal_tour_bruteforce, dijkstra, path_to


def show_dp_table(dp, parcels, capacity, max_w=30):
    w_cols = min(capacity, max_w)
    print("DP table (rows = parcels considered, cols = weight limit 0.."
          f"{w_cols}):")
    print("      " + "".join(f"{w:>4}" for w in range(w_cols + 1)))
    for i, row in enumerate(dp):
        label = "none" if i == 0 else parcels[i - 1].pid
        print(f"{label:>5} " + "".join(f"{v:>4}" for v in row[:w_cols + 1]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parcels", default="data/small_parcels.csv")
    ap.add_argument("--graph", default="data/small_graph.csv")
    ap.add_argument("--nodes", default="data/small_nodes.csv")
    ap.add_argument("--capacity", type=int, default=30, help="van capacity in kg")
    a = ap.parse_args()

    parcels, graph = load_parcels(a.parcels), load_graph(a.graph)
    try:
        names = load_nodes(a.nodes)
    except FileNotFoundError:
        names = {}
    nm = lambda n: f"{n} ({names[n]})" if n in names else str(n)

    r = plan(parcels, graph, a.capacity)
    small = len(parcels) <= 20

    print("=" * 64)
    print("MINI-COURIER PLANNER")
    print("=" * 64)
    print(f"Parcels loaded: {len(parcels)} | Graph nodes: {len(graph)} | "
          f"Van capacity: {a.capacity} kg\n")

    print("PHASE 2a - Parcels sorted by deadline (ties: higher priority first)")
    print(f"{'ID':<6}{'Dest':<6}{'Wt':<5}{'Pri':<5}{'Deadline':<10}{'Value':<6}")
    for p in r["ordered"][:15]:
        print(f"{p.pid:<6}{p.dest:<6}{p.weight:<5}{p.priority:<5}{p.deadline:<10}{p.value:<6}")

    print("\nPHASE 2b - Knapsack (dynamic programming)")
    if small:
        show_dp_table(r["dp"], r["ordered"], a.capacity)
    sel = r["selected"]
    print(f"\nSelected parcels : {[p.pid for p in sel]}")
    print(f"Total weight     : {sum(p.weight for p in sel)} / {a.capacity} kg")
    print(f"Total value      : {r['best_value']}")
    lo = [p.pid for p in r['left_over']]
    print(f"Left for next trip: {lo if len(lo) <= 20 else str(len(lo)) + ' parcels'}")

    print("\nPHASE 3 - Routing")
    stop_txt = [nm(s) for s in r["stops"]]
    print("Stops to visit   :", ", ".join(stop_txt if len(stop_txt) <= 15
          else stop_txt[:12] + [f"... ({len(stop_txt)} stops total)"]))
    print("Dijkstra distances from depot:")
    _, prev = dijkstra(graph, 0)
    shown = [s for s in r["stops"] if s != 0]
    for s in shown[:10]:
        print(f"  Depot -> {nm(s):<18} cost {r['dist'][0][s]:>5.1f}   "
              f"path {path_to(prev, s)}")
    if len(shown) > 10:
        print(f"  ... ({len(shown) - 10} more stops not shown)")
    print("\nNearest-neighbor delivery order:")
    tour_txt = [nm(s) for s in r["tour"]]
    if len(tour_txt) > 15:
        tour_txt = tour_txt[:12] + ["..."] + tour_txt[-3:]
    print("  " + " -> ".join(tour_txt))
    print(f"Delivery tour length (between stops): {r['length']:.1f}")
    fr = list(map(str, r["full_route"]))
    if len(fr) > 25:
        print(f"Full street-level route: {len(r['full_route'])} nodes, starts "
              + " -> ".join(fr[:12]) + " ...")
    else:
        print("Full street-level route:", " -> ".join(fr))

    k = len(r["stops"])
    if k <= 9:
        opt = optimal_tour_bruteforce(r["dist"], r["stops"])
        print(f"Optimal tour (brute force): {opt:.1f}  ->  nearest-neighbor is "
              f"{r['length'] / opt:.2f}x optimal")

    print("\nRUNTIME OF MAJOR STEPS")
    for step, t in r["timings"].items():
        print(f"  {step:<10}{t * 1000:>9.4f} ms")


if __name__ == "__main__":
    main()
