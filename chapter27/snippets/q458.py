def chunks(tokens, size, overlap):
    if size <= 0 or not 0 <= overlap < size:
        raise ValueError("invalid window")
    start = 0
    while start < len(tokens):
        end = min(start + size, len(tokens))
        yield start, end, tokens[start:end]
        if end == len(tokens):
            break
        start += size - overlap

result = list(chunks(list(range(7)), 4, 1))
assert result == [(0, 4, [0, 1, 2, 3]),
                  (3, 7, [3, 4, 5, 6])]
assert list(chunks([], 3, 1)) == []
assert list(chunks([9], 4, 2)) == [(0, 1, [9])]
try:
    list(chunks([1], 2, 2))
except ValueError:
    pass
else:
    raise AssertionError("invalid overlap accepted")
print("PASS Q458")
