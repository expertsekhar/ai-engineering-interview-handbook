from math import isclose

def online_stats(values):
    n, mean, m2 = 0, 0.0, 0.0
    for x in values:
        n += 1
        delta = x - mean
        mean += delta / n
        m2 += delta * (x - mean)
    if n == 0:
        raise ValueError("empty sample")
    return n, mean, m2 / n  # population variance

assert online_stats([7]) == (1, 7.0, 0.0)
n, avg, var = online_stats([1, 2, 3, 4])
assert n == 4 and isclose(avg, 2.5)
assert isclose(var, 1.25)
