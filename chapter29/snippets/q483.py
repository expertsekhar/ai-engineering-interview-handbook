def pack_context(candidates, allowed, budget):
    # Ranked tuples: (id, revision, token_count).
    # allowed: trusted snapshot of id -> approved revision.
    if type(budget) is not int or budget < 0:
        raise ValueError("invalid token budget")
    used, chosen, seen = 0, [], set()
    for doc_id, rev, size in candidates:
        if type(size) is not int or size <= 0:
            raise ValueError("invalid token count")
        if doc_id not in allowed or allowed[doc_id] != rev:
            continue
        if doc_id in seen or used + size > budget:
            continue
        chosen.append((doc_id, rev))
        seen.add(doc_id)
        used += size
    return chosen, used

rows = [("secret", 1, 1), ("a", 1, 2),
        ("a", 2, 3), ("b", 1, 6),
        ("a", 2, 3), ("c", 1, 2)]
result = pack_context(rows, {"a":2, "b":1, "c":1}, 5)
assert result == ([("a",2), ("c",1)], 5)
assert pack_context(rows, {}, 5) == ([], 0)
assert pack_context(rows, {"a":2}, 0) == ([], 0)
print("PASS Q483", result)
