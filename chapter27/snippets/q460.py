import math

def unit(v):
    if not v or not all(math.isfinite(x) for x in v):
        raise ValueError("invalid vector")
    scale = max(abs(x) for x in v)
    if scale == 0:
        raise ValueError("zero vector")
    scaled = [x / scale for x in v]
    norm = math.sqrt(math.fsum(x*x for x in scaled))
    return [x / norm for x in scaled]

def cosine(a, b):
    if len(a) != len(b):
        raise ValueError("dimension mismatch")
    x, y = unit(a), unit(b)
    score = math.fsum(i*j for i, j in zip(x, y))
    return max(-1.0, min(1.0, score))

assert math.isclose(cosine([1,2], [2,4]), 1)
assert math.isclose(cosine([1,0], [0,1]), 0)
assert math.isclose(cosine([1e308,0], [-1e308,0]), -1)
print("PASS Q460")
