import heapq
import math

def top_k(items, k):
    # Inputs have unique, comparable integer IDs.
    if k < 0:
        raise ValueError("negative k")
    heap = []
    for doc_id, score in items:
        if not math.isfinite(score):
            raise ValueError("non-finite score")
        rank = (score, -doc_id, doc_id)
        if k == 0:
            continue
        if len(heap) < k:
            heapq.heappush(heap, rank)
        elif rank > heap[0]:
            heapq.heapreplace(heap, rank)
    return [(r[2], r[0]) for r in sorted(heap, reverse=True)]

rows = [(4, .9), (2, .9), (7, .3), (1, .8)]
assert top_k(rows, 2) == [(2, .9), (4, .9)]
assert top_k(rows, 0) == []
assert top_k([], 3) == []
assert len(top_k(rows, 8)) == 4
print("PASS Q459")
