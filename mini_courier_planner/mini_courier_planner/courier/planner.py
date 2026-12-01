"""Integrates all phases into one pipeline."""
import time
from .sorting import sort_parcels
from .knapsack import knapsack
from .graph import (build_distance_matrix, nearest_neighbor_tour,
                    expand_route, DEPOT)


def plan(parcels, graph, capacity):
    timings = {}

    t = time.perf_counter()
    ordered = sort_parcels(parcels)
    timings["sorting"] = time.perf_counter() - t

    t = time.perf_counter()
    best_value, selected, dp = knapsack(ordered, capacity)
    timings["knapsack"] = time.perf_counter() - t

    stops = sorted({p.dest for p in selected} | {DEPOT})
    t = time.perf_counter()
    dist, prevs = build_distance_matrix(graph, stops)
    timings["dijkstra"] = time.perf_counter() - t

    t = time.perf_counter()
    tour, length = nearest_neighbor_tour(dist, stops)
    timings["tsp"] = time.perf_counter() - t

    full_route = expand_route(prevs, tour)
    left_over = [p for p in ordered if p not in selected]
    return {"ordered": ordered, "best_value": best_value, "selected": selected,
            "dp": dp, "stops": stops, "dist": dist, "tour": tour,
            "length": length, "full_route": full_route,
            "left_over": left_over, "timings": timings}
