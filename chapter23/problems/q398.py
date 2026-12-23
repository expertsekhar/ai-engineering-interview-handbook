from math import exp, isclose, isfinite

def softmax(xs):
    if not xs or not all(isfinite(x) for x in xs):
        raise ValueError("nonempty finite logits required")
    highest = max(xs)
    exps = [exp(x-highest) for x in xs]
    total = sum(exps)
    return [x/total for x in exps]

p = softmax([1000, 1001, 1002])
assert isclose(sum(p), 1.0)
assert p[0] < p[1] < p[2]
assert softmax([1000, 1000]) == [.5, .5]
assert softmax([-1000]) == [1.0]
