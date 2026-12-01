"""Random test-data generator (connected graph + parcels) for Phase 4."""
import csv
import random


def make_graph(n_nodes, extra_edges_factor=2, seed=1):
    rnd = random.Random(seed)
    graph = {i: [] for i in range(n_nodes)}
    edges = set()

    def add(u, v):
        if u != v and (min(u, v), max(u, v)) not in edges:
            w = rnd.randint(1, 20)
            edges.add((min(u, v), max(u, v)))
            graph[u].append((v, float(w)))
            graph[v].append((u, float(w)))

    for i in range(1, n_nodes):                 # spanning tree => connected
        add(i, rnd.randrange(i))
    for _ in range(n_nodes * extra_edges_factor):
        add(rnd.randrange(n_nodes), rnd.randrange(n_nodes))
    return graph


def make_parcels(n_parcels, n_nodes, seed=1):
    from .models import Parcel
    rnd = random.Random(seed)
    return [Parcel(f"P{i + 1:04d}", rnd.randrange(1, n_nodes), rnd.randint(1, 15),
                   rnd.randint(1, 5), rnd.randint(1, 24)) for i in range(n_parcels)]


def save_parcels(parcels, path):
    with open(path, "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["id", "dest", "weight", "priority", "deadline"])
        for p in parcels:
            wr.writerow([p.pid, p.dest, p.weight, p.priority, p.deadline])


def save_graph(graph, path):
    with open(path, "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["u", "v", "w"])
        for u in graph:
            for v, w in graph[u]:
                if u < v:
                    wr.writerow([u, v, w])
