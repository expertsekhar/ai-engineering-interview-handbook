import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

X, y = load_digits(return_X_y=True)
X = X.reshape(-1, 8, 8) / 16.0
A, B, u, v = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)
T, V, yt, yv = train_test_split(
    A, u, test_size=0.25, stratify=u, random_state=42
)
def patches(x):
    return sliding_window_view(x,(3,3),axis=(1,2)).reshape(-1,36,9)

rng = np.random.default_rng(42)
W = rng.normal(0, 0.25, (9,8))
b = np.zeros(8)
U = rng.normal(0, 0.12, (72,10))
c = np.zeros(10)
params = [W,b,U,c]

def forward(x, target, grad=False):
    p = patches(x)
    h = np.tanh(p @ W + b).reshape(-1,6,6,8)
    f = h.reshape(-1,3,2,3,2,8).mean((2,4)).reshape(-1,72)
    z = f @ U + c
    z -= z.max(axis=1, keepdims=True)
    e = np.exp(z)
    probs = e / e.sum(axis=1, keepdims=True)
    row = np.arange(len(target))
    loss = np.mean(np.log(e.sum(axis=1)) - z[row,target])
    if not grad:
        return loss, probs
    d = probs.copy()
    d[row,target] -= 1
    d /= len(target)
    du, dc = f.T @ d, d.sum(axis=0)
    df = (d @ U.T).reshape(-1,3,3,8)
    dh = df.repeat(2,1).repeat(2,2) / 4
    dz = (dh * (1-h*h)).reshape(-1,36,8)
    dw = np.einsum("bpi,bpo->io", p, dz)
    db = dz.sum((0,1))
    return [dw,db,du,dc]

g = forward(T[:8], yt[:8], True)[0][0,0]
old = W[0,0]
W[0,0] = old + 1e-5
plus = forward(T[:8], yt[:8])[0]
W[0,0] = old - 1e-5
minus = forward(T[:8], yt[:8])[0]
W[0,0] = old
assert abs(g - (plus-minus)/2e-5) < 1e-6
print("Convolution gradient check: PASS")

best_loss, best_epoch, best = float("inf"), 0, None
for epoch in range(1, 61):
    order = rng.permutation(len(T))
    for i in range(0, len(T), 64):
        idx = order[i:i+64]
        for par, g in zip(params, forward(T[idx], yt[idx], True)):
            par -= 0.3 * g
    loss, _ = forward(V, yv)
    if loss < best_loss:
        best_loss, best_epoch = loss, epoch
        best = [par.copy() for par in params]
for par, saved in zip(params, best):
    par[:] = saved
loss, p = forward(B, v)
assert np.allclose(p.sum(axis=1), 1)
print("Train/validation/test:", len(T), len(V), len(B))
print("Parameters:", sum(par.size for par in params))
print(f"Best epoch={best_epoch}; validation loss={best_loss:.3f}")
print(f"Test loss={loss:.3f}")
print(f"Test accuracy={(p.argmax(1)==v).mean():.3f}")
