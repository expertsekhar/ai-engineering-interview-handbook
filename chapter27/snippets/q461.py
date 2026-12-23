import math

def softmax(logits):
    if not logits or not all(math.isfinite(x) for x in logits):
        raise ValueError("empty/non-finite logits")
    anchor = max(logits)
    shifted = [math.exp(x - anchor) for x in logits]
    total = math.fsum(shifted)
    return [v / total for v in shifted]

p = softmax([1000, 1001, 1002])
assert math.isclose(sum(p), 1.0)
assert p[0] < p[1] < p[2]
assert all(math.isclose(x, y) for x, y in
           zip(p, softmax([0, 1, 2])))
assert softmax([5]) == [1.0]
print("PASS Q461", [round(x, 4) for x in p])
