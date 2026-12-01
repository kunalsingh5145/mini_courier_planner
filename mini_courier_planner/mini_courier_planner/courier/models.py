"""Data design (Phase 1): parcel record and file loaders."""
import csv
from dataclasses import dataclass


@dataclass
class Parcel:
    pid: str          # unique parcel id, e.g. "P01"
    dest: int         # delivery node in the graph (0 is the depot)
    weight: int       # kg (integer so the DP table can index by weight)
    priority: int     # 1 (low) .. 5 (urgent)
    deadline: int     # hours from now by which it must be delivered

    @property
    def value(self) -> int:
        """Knapsack value: higher priority and tighter deadline => more valuable.
        value = priority * 10 + urgency bonus (24 - deadline, never negative)."""
        return self.priority * 10 + max(0, 24 - self.deadline)


def load_parcels(path):
    parcels = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            parcels.append(Parcel(row["id"], int(row["dest"]), int(row["weight"]),
                                  int(row["priority"]), int(row["deadline"])))
    return parcels


def load_graph(path):
    """Edge-list CSV (u,v,w) -> adjacency list {u: [(v, w), ...]} (undirected)."""
    graph = {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            u, v, w = int(row["u"]), int(row["v"]), float(row["w"])
            graph.setdefault(u, []).append((v, w))
            graph.setdefault(v, []).append((u, w))
    return graph


def load_nodes(path):
    """Optional node-name file (id,name) used for readable output."""
    with open(path, newline="") as f:
        return {int(r["id"]): r["name"] for r in csv.DictReader(f)}
