
from typing import List, Callable, Any

# --- MergeSort (stabil) ---
def mergesort(arr: List[Any], key: Callable = lambda x: x):
    if len(arr) <= 1:
        return arr[:]
    mid = len(arr) // 2
    left = mergesort(arr[:mid], key)
    right = mergesort(arr[mid:], key)
    return _merge(left, right, key)

def _merge(left, right, key):
    i = j = 0
    out = []
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    if i < len(left): out.extend(left[i:])
    if j < len(right): out.extend(right[j:])
    return out

# --- QuickSort (ortalama hızlı, en kötü n^2) ---
def quicksort(arr: List[Any], key: Callable = lambda x: x):
    a = arr[:]
    _qs(a, 0, len(a)-1, key)
    return a

def _qs(a, lo, hi, key):
    if lo >= hi:
        return
    p = _partition(a, lo, hi, key)
    _qs(a, lo, p-1, key)
    _qs(a, p+1, hi, key)

def _partition(a, lo, hi, key):
    pivot = key(a[hi])
    i = lo
    for j in range(lo, hi):
        if key(a[j]) <= pivot:
            a[i], a[j] = a[j], a[i]
            i += 1
    a[i], a[hi] = a[hi], a[i]
    return i

# --- Binary Search (tam eşleşme) ---
def binary_search_sorted(arr: List[Any], target, key: Callable = lambda x: x):
    lo, hi = 0, len(arr)-1
    tgt = target
    while lo <= hi:
        mid = (lo + hi) // 2
        kv = key(arr[mid])
        if kv == tgt:
            return mid
        if kv < tgt:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1
