import numpy as np

rng = np.random.default_rng(42)
d_in, d_out, rank = 24, 12, 3
W = rng.normal(0, 0.18, (d_out, d_in))
original = W.copy()
# Teacher differs from W by a rank-3 update.
teacher = W + (rng.normal(size=(d_out, rank))
               @ rng.normal(size=(rank, d_in))) * 0.35

def make_data(n):
    x = rng.normal(size=(n, d_in))
    y = (x @ teacher.T).argmax(axis=1)
    return x, y

X, y = make_data(1500)
Xt, yt = make_data(400)  # independent test examples
A = rng.normal(0, 0.1, (rank, d_in))
B = np.zeros((d_out, rank))
scale = 6 / rank

def logits(x):
    return x @ W.T + scale * (x @ A.T) @ B.T

def cross_entropy(z, target):
    z = z - z.max(axis=1, keepdims=True)
    ex = np.exp(z)
    p = ex / ex.sum(axis=1, keepdims=True)
    ids = np.arange(len(target))
    loss = -np.mean(z[ids, target] -
                    np.log(ex.sum(axis=1)))
    p[ids, target] -= 1
    return loss, p / len(target)

def accuracy(z, labels):
    return np.mean(z.argmax(axis=1) == labels)

baseline = accuracy(logits(Xt), yt)
first_loss, _ = cross_entropy(logits(X), y)
assert np.allclose(logits(Xt), Xt @ W.T)
# Full-batch gradient descent, adapter only.
for _ in range(500):
    hidden = X @ A.T
    loss, G = cross_entropy(logits(X), y)
    dB = scale * G.T @ hidden
    dA = scale * (G @ B).T @ X
    A -= 0.12 * dA
    B -= 0.12 * dB

final_loss, _ = cross_entropy(logits(X), y)
adapted = accuracy(logits(Xt), yt)
merged = W + scale * B @ A
assert np.array_equal(W, original)
assert np.allclose(logits(Xt), Xt @ merged.T)
assert final_loss < first_loss
assert adapted > baseline + 0.2
print(f"Base parameters: {W.size}")
print(f"Adapter parameters: {A.size + B.size}")
print(f"Train loss: {first_loss:.3f} -> {final_loss:.3f}")
print(f"Test accuracy: {baseline:.1%} -> {adapted:.1%}")
print("Frozen base and merge equivalence: PASS")
