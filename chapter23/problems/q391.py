def first_at_least(scores, target):
    lo, hi = 0, len(scores)
    while lo < hi:
        mid = (lo + hi) // 2
        if scores[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo

s = [.1, .4, .4, .8]
assert first_at_least(s, .4) == 1
assert first_at_least(s, .9) == len(s)
assert first_at_least(s, 0) == 0
assert first_at_least([], .5) == 0
