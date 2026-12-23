from math import exp, log1p, isclose

def sigmoid(z):
    if z >= 0:
        return 1 / (1 + exp(-z))
    ez = exp(z)
    return ez / (1 + ez)

def binary_loss(z, y):
    if y not in (0, 1):
        raise ValueError("binary target required")
    # Stable loss from the logit; no log(rounded p).
    return max(z, 0) - z*y + log1p(exp(-abs(z)))

assert sigmoid(0) == .5
assert sigmoid(1000) == 1
assert sigmoid(-1000) == 0
assert isclose(binary_loss(0, 1), .69314718056)
assert binary_loss(1000, 0) == 1000
assert binary_loss(-1000, 1) == 1000
