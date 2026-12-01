# Mini-Courier Planner – Project Report

## Phase 1 – Problem design and planning

**Problem.** A courier van starts at a depot, has a weight limit, and has more parcels
waiting than it can carry. We must decide (a) which parcels go first, (b) which set of
parcels to load for this trip, and (c) in what order to visit the delivery points and
which roads to take.

**Data design**
* Parcel: `id, dest (graph node), weight (int kg), priority (1–5), deadline (hours)`.
* Value of a parcel (used by knapsack): `priority × 10 + max(0, 24 − deadline)`, so urgent,
  high-priority parcels are worth more.
* Graph: undirected, weighted adjacency list `{node: [(neighbor, distance)]}`; node 0 = depot.

**Algorithm selection**

| Task | Algorithm | Why |
|---|---|---|
| Prioritise parcels | Merge sort (key = deadline, then higher priority) | O(n log n) always, stable |
| Choose parcels for one trip | 0/1 Knapsack, dynamic programming | Each parcel is taken whole or not at all; DP gives the exact optimum |
| Shortest paths | Dijkstra with a min-heap | Non-negative road lengths; O((V+E) log V) |
| Overall route | Nearest-neighbor TSP approximation | TSP is NP-hard; greedy is fast (O(k²)) |

**How the parts work together**
```
parcels.csv ──► Merge sort ──► Knapsack DP ──► selected parcels ──► set of stops
graph.csv ─────────────────────────────────────► Dijkstra from each stop ──► distance matrix
                                         Nearest-neighbor TSP ──► stop order ──► full road route
```
Sorting orders the candidates by urgency, the knapsack selects the best load, Dijkstra
turns road data into shortest distances between the chosen stops, and nearest-neighbor
uses those distances to order the visits. Each stage is timed.

## Phase 2 – Prioritisation and box filling (sample run, capacity 30 kg)

Sorted order (earliest deadline first): P02, P06, P09, P04, P12, P01, P10, P07, P03, P08, P11, P05.

The knapsack DP table is printed in `results/output_small.txt`. Result:

* Selected parcels: **P02, P09, P12, P01, P10, P03**
* Weight 30 / 30 kg, total value **311**
* Left for next trip: P06, P04, P07, P08, P11, P05

Note that P06 (priority 5, deadline 3) is *not* loaded even though it is urgent: its 7 kg
would displace more total value than it adds. This is the difference between DP and a
greedy "take the most urgent first" approach. The DP result was verified against
exhaustive search on 15 random inputs.

## Phase 3 – Route maker (sample run)

Stops: Depot, Sector 14, Cyber Hub, DLF Phase 3, Palam Vihar.

Dijkstra from depot: Sector 14 = 4 (0→1), Cyber Hub = 7 (0→2), DLF Phase 3 = 9 (0→1→3),
Palam Vihar = 11 (0→5→9).

Nearest-neighbor order: **Depot → Sector 14 → DLF Phase 3 → Cyber Hub → Palam Vihar → Depot**,
tour length **38**. Full road route: 0→1→3→2→3→7→8→9→5→0.
Brute force over all orders also gives 38, so here the heuristic is optimal (1.00×).
In general nearest-neighbor can be noticeably worse than optimal.

## Phase 4 – Performance testing (from `results/benchmark_output.txt`)

Timings in seconds on the test machine (will vary on yours).

**Sorting** (charts: `results/chart_sorting.png`)

| n | Merge | Insertion | Bubble |
|---|---|---|---|
| 100 | 0.00014 | 0.00045 | 0.00065 |
| 1000 | 0.00188 | 0.03416 | 0.06989 |
| 4000 | 0.00920 | 0.62372 | 1.54249 |

Merge sort grows roughly n log n; insertion and bubble sort grow roughly n² (4× the data
→ ~16–18× the time), matching theory.

**Knapsack:** time doubles when n doubles (O(n·W) with W fixed) – `chart_knapsack.png`.

**Graph:** single-source Dijkstra grows slowly with graph size (4000 nodes ≈ 8 ms);
nearest-neighbor over 40 stops is well under a millisecond – `chart_graph.png`.

**End-to-end pipeline** (`chart_pipeline.png`)

| Case | Parcels | Nodes | Sort | Knapsack | Dijkstra | TSP | Total |
|---|---|---|---|---|---|---|---|
| Small | 12 | 10 | 0.00003 | 0.00013 | 0.00007 | 0.00001 | 0.00024 |
| Medium | 500 | 300 | 0.00092 | 0.02432 | 0.02683 | 0.00054 | 0.0526 |
| Large | 3000 | 2000 | 0.00852 | 0.44131 | 0.82858 | 0.00701 | 1.285 |

**Correctness evidence:** `results/test_output.txt` – 8 tests pass (sorts vs Python `sorted`,
stability, knapsack vs brute force, Dijkstra vs Bellman-Ford, tour validity and
never shorter than the exact optimum).

**Optimisation suggestions**
1. Dijkstra dominates on large inputs because it runs once per stop. Run it only from the
   stops, stop early once all stops are settled, or use A* when coordinates are available.
2. Knapsack keeps a full n×W table. If the selected list is not needed, a 1-D array cuts
   memory to O(W) (the table is only needed here for backtracking and display).
3. Improve the TSP route with 2-opt after nearest-neighbor, or use MST-based 2-approximation
   (Christofides-style) for a guaranteed bound.
4. Python's built-in `sorted` (Timsort) would be faster in practice than hand-written merge
   sort; the hand-written version is kept to demonstrate the algorithm.
5. Leftover parcels can be fed back into the planner to create the next trip's plan.

## Complexity summary

| Step | Time | Space |
|---|---|---|
| Merge sort | O(n log n) | O(n) |
| Knapsack DP | O(n·W) | O(n·W) |
| Dijkstra (heap) | O((V+E) log V) per source | O(V) |
| Nearest-neighbor | O(k²) | O(k) |
| Whole pipeline | O(n log n + nW + k(V+E) log V + k²) | – |

## Limitations
* Single van and single trip (leftover parcels are listed, not re-planned automatically).
* Deadlines affect parcel value but travel time is not checked against deadlines.
* Weights must be integers for the DP table.
* Nearest-neighbor gives no optimality guarantee.

## Evidence files
`results/output_small.txt`, `results/output_large.txt`, `results/test_output.txt`,
`results/benchmark_output.txt`, and the four `results/chart_*.png` charts.
Replace/add screenshots of your own terminal runs if your instructor wants screenshots.
