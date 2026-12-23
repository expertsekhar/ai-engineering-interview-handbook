from math import isclose

train = [(-2, -3), (-1, -1), (0, 1), (1, 3), (2, 5)]
test = [(-3, -5), (3, 7)]

def mse(data, w, b):
    return sum((w*x + b - y)**2 for x, y in data) / len(data)

def gradients(data, w, b):
    errors = [(x, w*x + b - y) for x, y in data]
    n = len(errors)
    dw = 2 * sum(x*e for x, e in errors) / n
    db = 2 * sum(e for _, e in errors) / n
    return dw, db

w, b = 0.0, 0.0
dw, db = gradients(train, w, b)
eps = 1e-5
num_w = (mse(train, w+eps, b) - mse(train, w-eps, b)) / (2*eps)
num_b = (mse(train, w, b+eps) - mse(train, w, b-eps)) / (2*eps)
assert isclose(dw, num_w, abs_tol=1e-7)
assert isclose(db, num_b, abs_tol=1e-7)

print(f"Initial train MSE: {mse(train, w, b):.6f}")
lr = 0.1
for step in range(100):
    dw, db = gradients(train, w, b)
    w, b = w - lr*dw, b - lr*db

print(f"Learned w={w:.6f}, b={b:.6f}")
print(f"Final train MSE: {mse(train, w, b):.6f}")
print(f"Held-out MSE: {mse(test, w, b):.6f}")
assert abs(w - 2) < 1e-6 and abs(b - 1) < 1e-6
assert mse(test, w, b) < 1e-10
