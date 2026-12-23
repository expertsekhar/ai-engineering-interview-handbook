def merge_ranges(ranges):
    out = []
    for a, b in sorted(ranges):
        if a >= b:
            raise ValueError("require start < end")
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out

assert merge_ranges([(5, 8), (1, 3), (3, 6)]) == [(1, 8)]
assert merge_ranges([(1, 2), (3, 4)]) == [(1, 2), (3, 4)]
assert merge_ranges([]) == []
