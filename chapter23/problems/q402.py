from collections import defaultdict

def rrf(rankings, c=60):
    if c < 0:
        raise ValueError("nonnegative c required")
    score = defaultdict(float)
    for ranking in rankings:
        for rank, doc in enumerate(dict.fromkeys(ranking), 1):
            score[doc] += 1 / (c + rank)
    return sorted(score, key=lambda d: (-score[d], d))

assert rrf([["a", "b"], ["b", "c"]]) == ["b", "a", "c"]
assert rrf([["a", "a", "b"], ["b"]]) == ["b", "a"]
assert rrf([]) == []
