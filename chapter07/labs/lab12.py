import numpy as np

X = np.array([[0., 0.], [0., 1.], [1., 0.], [1., 1.]])
y = np.array([[0.], [1.], [1.], [0.]])
rng = np.random.default_rng(42)
W1 = rng.normal(0, 0.8, (2, 4))
b1 = np.zeros((1, 4))
W2 = rng.normal(0, 0.8, (4, 1))
b2 = np.zeros((1, 1))
params = [W1, b1, W2, b2]

def forward():
    h = np.tanh(X @ W1 + b1)
    z = h @ W2 + b2
    p = np.exp(-np.logaddexp(0., -z))
    loss = np.mean(np.logaddexp(0., z) - y*z)
    return h, p, loss

def gradients():
    h, p, _ = forward()
    dz = (p - y) / len(X)
    dW2 = h.T @ dz
    db2 = dz.sum(axis=0, keepdims=True)
    dh = (dz @ W2.T) * (1 - h*h)
    dW1 = X.T @ dh
    db1 = dh.sum(axis=0, keepdims=True)
    return [dW1, db1, dW2, db2]

eps = 1e-5
for param, analytic in zip(params, gradients()):
    for idx in np.ndindex(param.shape):
        original = param[idx]
        param[idx] = original + eps
        plus = forward()[2]
        param[idx] = original - eps
        minus = forward()[2]
        param[idx] = original
        numeric = (plus - minus) / (2 * eps)
        assert abs(numeric - analytic[idx]) < 1e-6
print("Gradient check: PASS")
print(f"Initial loss={forward()[2]:.4f}")

for epoch in range(3000):
    for param, grad in zip(params, gradients()):
        param -= 0.1 * grad

_, probabilities, loss = forward()
pred = (probabilities >= 0.5).astype(int)
assert np.array_equal(pred, y.astype(int))
print(f"Final loss={loss:.4f}")
print("Probabilities:", probabilities.ravel().round(3))
print("Predicted XOR:", pred.ravel())
