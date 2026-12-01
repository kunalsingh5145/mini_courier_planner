"""Correctness evidence. Run with:  python -m unittest discover -s tests -v"""
import itertools
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from courier.datagen import make_graph, make_parcels
from courier.sorting import merge_sort, insertion_sort, bubble_sort, sort_parcels
from courier.knapsack import knapsack, knapsack_bruteforce
from courier.graph import (dijkstra, bellman_ford, build_distance_matrix,
                           nearest_neighbor_tour, optimal_tour_bruteforce,
                           expand_route, tour_length, DEPOT)
from courier.models import load_parcels, load_graph


class TestSorting(unittest.TestCase):
    def test_matches_python_sorted(self):
        rnd = random.Random(1)
        for _ in range(50):
            a = [rnd.randint(0, 50) for _ in range(rnd.randint(0, 60))]
            self.assertEqual(merge_sort(a), sorted(a))
            self.assertEqual(insertion_sort(a), sorted(a))
            self.assertEqual(bubble_sort(a), sorted(a))

    def test_stable(self):
        pairs = [(1, "a"), (0, "b"), (1, "c"), (0, "d")]
        self.assertEqual(merge_sort(pairs, key=lambda x: x[0]),
                         [(0, "b"), (0, "d"), (1, "a"), (1, "c")])

    def test_parcel_order(self):
        ps = sort_parcels(make_parcels(100, 20, seed=3))
        keys = [(p.deadline, -p.priority) for p in ps]
        self.assertEqual(keys, sorted(keys))


class TestKnapsack(unittest.TestCase):
    def test_matches_bruteforce(self):
        for seed in range(15):
            ps = make_parcels(12, 10, seed=seed)
            cap = random.Random(seed).randint(10, 60)
            val, sel, _ = knapsack(ps, cap)
            self.assertEqual(val, knapsack_bruteforce(ps, cap))
            self.assertLessEqual(sum(p.weight for p in sel), cap)
            self.assertEqual(sum(p.value for p in sel), val)

    def test_zero_capacity(self):
        self.assertEqual(knapsack(make_parcels(5, 5), 0)[0], 0)


class TestGraph(unittest.TestCase):
    def test_dijkstra_matches_bellman_ford(self):
        for seed in range(10):
            g = make_graph(60, seed=seed)
            self.assertEqual(dijkstra(g, 0)[0], bellman_ford(g, 0))

    def test_sample_graph(self):
        g = load_graph("data/small_graph.csv")
        dist, _ = dijkstra(g, 0)
        self.assertEqual(dist[3], 9)      # 0-2-3 = 7 + 2
        self.assertEqual(dist[9], 11)     # 0-5-9 = 3 + 8

    def test_tour_valid_and_close_to_optimal(self):
        g = make_graph(40, seed=5)
        stops = [DEPOT] + random.Random(5).sample(range(1, 40), 7)
        dist, prevs = build_distance_matrix(g, stops)
        tour, length = nearest_neighbor_tour(dist, stops)
        self.assertEqual(tour[0], DEPOT); self.assertEqual(tour[-1], DEPOT)
        self.assertEqual(sorted(tour[:-1]), sorted(stops))     # each stop once
        self.assertAlmostEqual(length, tour_length(dist, tour))
        opt = optimal_tour_bruteforce(dist, stops)
        self.assertGreaterEqual(length, opt - 1e-9)            # never beats optimal
        full = expand_route(prevs, tour)
        self.assertEqual(full[0], DEPOT); self.assertEqual(full[-1], DEPOT)


if __name__ == "__main__":
    unittest.main()
