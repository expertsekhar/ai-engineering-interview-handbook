from collections import Counter

def top_terms(tokens, k):
    if k < 0:
        raise ValueError("k must be nonnegative")
    counts = Counter(tokens)
    ranked = sorted(counts.items(),
                    key=lambda p: (-p[1], p[0]))
    return ranked[:k]

xs = ["rag", "ml", "rag", "ai", "ml"]
assert top_terms(xs, 2) == [("ml", 2), ("rag", 2)]
assert top_terms(xs, 0) == []
assert top_terms(["a"], 5) == [("a", 1)]
assert top_terms([], 2) == []
