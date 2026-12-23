from math import exp, log1p, isclose

def sigmoid(z):
    if z >= 0:
        return 1/(1+exp(-z))
    ez = exp(z)
    return ez/(1+ez)

def loss_grad(rows, w, b):
    if not rows:
        raise ValueError("nonempty training rows required")
    loss = dw = db = 0.
    for x, y in rows:
        z = w*x+b
        loss += max(z, 0)-z*y+log1p(exp(-abs(z)))
        error = sigmoid(z)-y
        dw += error*x
        db += error
    n = len(rows)
    return loss/n, dw/n, db/n

def train(rows, epochs=250, lr=.2):
    w = b = 0.
    start, _, _ = loss_grad(rows, w, b)
    for _ in range(epochs):
        _, dw, db = loss_grad(rows, w, b)
        w -= lr*dw
        b -= lr*db
    end, _, _ = loss_grad(rows, w, b)
    return w, b, start, end

def gradient_check(rows):
    w, b, eps = .2, -.1, 1e-5
    _, dw, db = loss_grad(rows, w, b)
    n_dw = (loss_grad(rows, w+eps, b)[0] -
            loss_grad(rows, w-eps, b)[0]) / (2*eps)
    n_db = (loss_grad(rows, w, b+eps)[0] -
            loss_grad(rows, w, b-eps)[0]) / (2*eps)
    assert isclose(dw, n_dw, rel_tol=1e-6, abs_tol=1e-8)
    assert isclose(db, n_db, rel_tol=1e-6, abs_tol=1e-8)

train_rows = [(-3, 0), (-2, 0), (-1, 0),
              (1, 1), (2, 1), (3, 1)]
test_rows = [(-2.5, 0), (-1.5, 0), (1.5, 1), (2.5, 1)]
gradient_check(train_rows)
w, b, start, end = train(train_rows)
pred = [int(sigmoid(w*x+b) >= .5) for x, _ in test_rows]
actual = [y for _, y in test_rows]
acc = sum(p == y for p, y in zip(pred, actual))/len(actual)
assert end < start and w > 0
assert pred == actual
assert loss_grad([(1, 1)], 1000, 0)[0] == 0.0
print("Gradient check: PASS")
print(f"Training loss: {start:.4f} -> {end:.4f}")
print(f"Weights: w={w:.4f}, b={b:.4f}")
print(f"Held-out predictions: {pred}; accuracy={acc:.2f}")
print("PASS: stable loss and gradient descent")
