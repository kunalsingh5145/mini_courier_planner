"""Phase 2a: parcel prioritisation.
Merge sort is the chosen algorithm: O(n log n) in best/average/worst case and
STABLE, so parcels with equal keys keep their original order.
Insertion sort and bubble sort are included only for the Phase 4 comparison."""


def merge_sort(items, key=lambda x: x):
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    merged, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):   # <= keeps the sort stable
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def insertion_sort(items, key=lambda x: x):
    a = list(items)
    for i in range(1, len(a)):
        cur, j = a[i], i - 1
        while j >= 0 and key(a[j]) > key(cur):
            a[j + 1] = a[j]; j -= 1
        a[j + 1] = cur
    return a


def bubble_sort(items, key=lambda x: x):
    a = list(items)
    n = len(a)
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            if key(a[j]) > key(a[j + 1]):
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
        if not swapped:
            break
    return a


def priority_key(p):
    """Earliest deadline first; ties broken by higher priority."""
    return (p.deadline, -p.priority)


def sort_parcels(parcels):
    return merge_sort(parcels, key=priority_key)
