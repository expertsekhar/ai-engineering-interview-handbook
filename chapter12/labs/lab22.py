import numpy as np

rng = np.random.default_rng(12)
d, k, r = 32, 16, 2
scale = 2.0 / r
W = rng.normal(0, .2, (k, d))
W.setflags(write=False)
original = W.copy()
U = rng.normal(0, .5, (k, r))
V = rng.normal(0, .5, (r, d))
teacher = W + U @ V

def dataset(n):
    x = rng.normal(size=(n, d))
    return x, x @ teacher.T

x, y = dataset(256)
val, vy = dataset(64)
test, ty = dataset(64)
A = rng.normal(0, .05, (r, d))
B = np.zeros((k, r))

def predict(x):
    return x @ W.T + scale * (x @ A.T) @ B.T

def mse(x, y):
    return np.mean((predict(x) - y)**2)

# Initial adapter changes nothing.
assert np.allclose(predict(test), test @ W.T)
initial = mse(test, ty)
best = np.inf
for epoch in range(450):
    z = x @ A.T
    err = 2 * (predict(x) - y) / y.size
    gB = scale * err.T @ z
    gA = scale * (err @ B).T @ x
    B -= .18 * gB
    A -= .18 * gA
    score = mse(val, vy)
    if score < best:
        best = score
        saved = A.copy(), B.copy()

A, B = saved
final = mse(test, ty)
merged = W + scale * B @ A
delta = np.max(np.abs(predict(test) - test @ merged.T))
assert np.array_equal(W, original)
assert np.linalg.matrix_rank(B @ A) <= r
assert final < initial * .02
assert delta < 1e-10
print("Trainable / base:", A.size+B.size, "/", W.size)
print("Initial test MSE:", round(initial, 6))
print("Final test MSE:", round(final, 9))
print("Merge max error:", f"{delta:.2e}")
print("Frozen base and rank checks: PASS")
