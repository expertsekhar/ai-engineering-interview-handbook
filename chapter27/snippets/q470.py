def token_batches(requests, budget):
    # FIFO, each item is (id, reserved_tokens).
    if type(budget) is not int or budget <= 0:
        raise ValueError("invalid budget")
    batch, used = [], 0
    for key, tokens in requests:
        if type(tokens) is not int or not 0 < tokens <= budget:
            raise ValueError("request cannot fit")
        if used + tokens > budget:
            yield batch
            batch, used = [], 0
        batch.append((key, tokens))
        used += tokens
    if batch:
        yield batch

rows = [("a",3), ("b",4), ("c",5), ("d",2)]
out = list(token_batches(rows, 7))
assert out == [[("a",3), ("b",4)], [("c",5), ("d",2)]]
assert all(sum(n for _, n in b) <= 7 for b in out)
assert list(token_batches([], 7)) == []
print("PASS Q470")
