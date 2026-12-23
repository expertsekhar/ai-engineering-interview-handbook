def batch_lengths(lengths, limit):
    if type(limit) is not int or limit <= 0:
        raise ValueError("positive limit required")
    batch, used = [], 0
    for size in lengths:
        if type(size) is not int or not 0 < size <= limit:
            raise ValueError("invalid item size")
        if used + size > limit:
            yield batch
            batch, used = [], 0
        batch.append(size)
        used += size
    if batch:
        yield batch

assert list(batch_lengths([3, 2, 4, 1], 5)) == [[3, 2], [4, 1]]
assert list(batch_lengths([], 5)) == []
assert list(batch_lengths([5], 5)) == [[5]]
