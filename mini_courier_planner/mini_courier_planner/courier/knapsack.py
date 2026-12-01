"""Phase 2b: 0/1 knapsack by dynamic programming = best set of parcels for one trip."""


def knapsack(parcels, capacity):
    """Return (best_value, selected_parcels, dp_table).
    dp[i][w] = best value using the first i parcels with weight limit w.
    Time O(n * W), space O(n * W) (full table kept so we can backtrack/show it)."""
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        p = parcels[i - 1]
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]                       # skip parcel i
            if p.weight <= w:                             # or take it
                dp[i][w] = max(dp[i][w], dp[i - 1][w - p.weight] + p.value)
    # backtrack to recover which parcels were taken
    selected, w = [], capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            selected.append(parcels[i - 1])
            w -= parcels[i - 1].weight
    selected.reverse()
    return dp[n][capacity], selected, dp


def knapsack_bruteforce(parcels, capacity):
    """Exhaustive O(2^n) check used only to verify the DP on small inputs."""
    best = 0
    n = len(parcels)
    for mask in range(1 << n):
        wt = val = 0
        for i in range(n):
            if mask >> i & 1:
                wt += parcels[i].weight
                val += parcels[i].value
        if wt <= capacity and val > best:
            best = val
    return best
