from collections import deque
from math import isfinite

def window_counts(times, width):
    if not isfinite(width) or width <= 0:
        raise ValueError("positive width required")
    q, out = deque(), []
    last = float("-inf")
    for t in times:
        if not isfinite(t) or t < last:
            raise ValueError("timestamps must be finite and sorted")
        last = t
        q.append(t)
        while q and q[0] <= t - width:
            q.popleft()
        out.append(len(q))
    return out

assert window_counts([1, 2, 4, 7], 3) == [1, 2, 2, 1]
assert window_counts([2, 2], 1) == [1, 2]
assert window_counts([], 3) == []
