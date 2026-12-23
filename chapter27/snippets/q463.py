def retrieval_metrics(ranked, relevant, k):
    if k <= 0:
        raise ValueError("k must be positive")
    if not relevant:
        return None, None
    # First occurrence per ID defines ranking.
    seen = set()
    hits = 0
    first = 0.0
    rank = 0
    for doc in ranked:
        if doc in seen:
            continue
        seen.add(doc)
        rank += 1
        if doc in relevant:
            hits += 1
            if first == 0:
                first = 1 / rank
        if rank == k:
            break
    return hits / len(relevant), first

assert retrieval_metrics(["a","a","b","c"], {"b","c"}, 2) == (.5,.5)
assert retrieval_metrics([], {"b"}, 2) == (0,0)
assert retrieval_metrics(["a"], set(), 2) == (None,None)
print("PASS Q463")
