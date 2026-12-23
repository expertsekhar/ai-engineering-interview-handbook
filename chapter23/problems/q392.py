from heapq import nlargest
from math import isfinite

def top_scores(rows, k):
    if k < 0:
        raise ValueError("k must be nonnegative")
    def valid():
        for doc, score in rows:
            if not isfinite(score):
                raise ValueError("nonfinite score")
            yield (score, doc)
    # Ties: lexicographically larger ID comes first.
    return [(doc, score) for score, doc in
            nlargest(k, valid())]

rows = [("a", .3), ("b", .7), ("c", .7), ("d", .2)]
assert top_scores(iter(rows), 2) == [("c", .7), ("b", .7)]
assert top_scores([], 2) == []
assert top_scores(rows, 0) == []
