def retrieval_metrics(ranking, relevant, k):
    if k <= 0:
        raise ValueError("positive k required")
    relevant = set(relevant)
    # Deduplicate preserving first rank.
    unique = list(dict.fromkeys(ranking))
    hits = len(set(unique[:k]) & relevant)
    precision = hits / k  # unfilled ranks are misses
    recall = hits / len(relevant) if relevant else 0.0
    return precision, recall

assert retrieval_metrics(["a", "a", "b"], {"a", "b"}, 2) == (1, 1)
assert retrieval_metrics(["a"], {"a", "b"}, 2) == (.5, .5)
assert retrieval_metrics([], set(), 2) == (0, 0)
