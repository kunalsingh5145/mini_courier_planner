"""Phase 3: Dijkstra shortest paths + nearest-neighbor TSP approximation."""
import heapq
import itertools

DEPOT = 0


def dijkstra(graph, source):
    """Min-heap Dijkstra. Returns (dist, prev). O((V + E) log V)."""
    dist = {node: float("inf") for node in graph}
    prev = {node: None for node in graph}
    dist[source] = 0
    heap = [(0, source)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue                      # stale heap entry
        for v, w in graph[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(heap, (nd, v))
    return dist, prev


def path_to(prev, target):
    path = []
    while target is not None:
        path.append(target)
        target = prev[target]
    return path[::-1]


def bellman_ford(graph, source):
    """Reference implementation used only to verify Dijkstra in the tests."""
    dist = {n: float("inf") for n in graph}
    dist[source] = 0
    for _ in range(len(graph) - 1):
        for u in graph:
            for v, w in graph[u]:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
    return dist


def build_distance_matrix(graph, stops):
    """Run Dijkstra from every stop -> shortest distances and predecessor maps."""
    dist, prevs = {}, {}
    for s in stops:
        dist[s], prevs[s] = dijkstra(graph, s)
    return dist, prevs


def nearest_neighbor_tour(dist, stops, start=DEPOT):
    """Greedy TSP approximation: always go to the closest unvisited stop, then
    return to the start. O(k^2) for k stops. Not optimal but fast."""
    unvisited = set(stops) - {start}
    tour, cur, total = [start], start, 0.0
    while unvisited:
        nxt = min(unvisited, key=lambda s: dist[cur][s])
        total += dist[cur][nxt]
        tour.append(nxt)
        unvisited.remove(nxt)
        cur = nxt
    total += dist[cur][start]
    tour.append(start)
    return tour, total


def tour_length(dist, tour):
    return sum(dist[a][b] for a, b in zip(tour, tour[1:]))


def optimal_tour_bruteforce(dist, stops, start=DEPOT):
    """Exact TSP by trying all permutations (small k only) to measure the
    quality of the nearest-neighbor approximation."""
    others = [s for s in stops if s != start]
    best = float("inf")
    for perm in itertools.permutations(others):
        t = [start, *perm, start]
        best = min(best, tour_length(dist, t))
    return best


def expand_route(prevs, tour):
    """Turn the stop sequence into the full street-level node path."""
    full = [tour[0]]
    for a, b in zip(tour, tour[1:]):
        full.extend(path_to(prevs[a], b)[1:])
    return full
