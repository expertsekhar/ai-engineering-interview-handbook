def rrf(rankings, constant=60):
    if constant <= 0:
        raise ValueError("constant must be positive")
    scores = {}
    for ranking in rankings:
        seen = set()
        rank = 0
        for item in ranking:
            if item in seen:
                continue
            seen.add(item)
            rank += 1
            scores[item] = scores.get(item, 0) + 1/(constant+rank)
    return sorted(scores, key=lambda x: (-scores[x], x))

assert rrf([["A","B","C"], ["B","D"]]) == ["B","A","D","C"]
assert rrf([["A","A","B"], ["B"]]) == ["B","A"]
assert rrf([]) == []
print("PASS Q464")
