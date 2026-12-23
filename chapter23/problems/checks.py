from random import Random
from bisect import bisect_left
from q391 import first_at_least
from q392 import top_scores
from q394 import topo

rng = Random(42)
for _ in range(100):
    xs = sorted(rng.randrange(20) for _ in range(30))
    t = rng.randrange(25)
    assert first_at_least(xs, t) == bisect_left(xs, t)
    rows = [(str(i), x) for i, x in enumerate(xs)]
    k = rng.randrange(32)
    expected = sorted(rows, key=lambda p: (p[1], p[0]),
                      reverse=True)[:k]
    assert top_scores(iter(rows), k) == expected

try:
    topo({"a": ["b"], "b": ["a"]})
except ValueError:
    pass
else:
    raise AssertionError("cycle not detected")
print("PASS: 200 randomized comparisons and cycle test")
