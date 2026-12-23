import numpy as np

rng = np.random.default_rng(42)
# Synthetic signal; split raw timeline first.
t = np.arange(1500)
series = (np.sin(.09*t) + .3*np.cos(.17*t)
          + rng.normal(0, .045, len(t)))
train, val, test = np.split(series, [900, 1200])
mu, sd = train.mean(), train.std()
T, H = 24, 12

def windows(block):
    z = (block-mu)/sd
    w = np.lib.stride_tricks.sliding_window_view(z, T+1)
    return w[:, :-1, None].copy(), w[:, -1:].copy()

X, Y = windows(train)
V, A = windows(val)
S, B = windows(test)
wx = rng.normal(0, .2, (1, H))
wh = rng.normal(0, .15, (H, H))
bh = np.zeros(H)
wy = rng.normal(0, .2, (H, 1))
by = np.zeros(1)
params = [wx, wh, bh, wy, by]

def loss_grad(x, y, grads=False):
    hs = [np.zeros((len(x), H))]
    for k in range(T):
        hs.append(np.tanh(x[:, k]@wx + hs[-1]@wh + bh))
    pred = hs[-1]@wy + by
    err = pred-y
    loss = np.mean(err**2)
    if not grads:
        return loss, pred
    dy = 2*err/len(x)
    dwy, dby = hs[-1].T@dy, dy.sum(axis=0)
    dh = dy@wy.T
    dxw, dhw, dbh = np.zeros_like(wx), np.zeros_like(wh), np.zeros_like(bh)
    for k in range(T-1, -1, -1):
        da = dh * (1-hs[k+1]**2)
        dxw += x[:, k].T@da
        dhw += hs[k].T@da
        dbh += da.sum(axis=0)
        dh = da@wh.T
    return loss, [dxw, dhw, dbh, dwy, dby]

# Central-difference check for a recurrent weight.
_, g = loss_grad(X[:8], Y[:8], True)
old = wh[0, 1]
eps = 1e-5
wh[0, 1] = old+eps
plus, _ = loss_grad(X[:8], Y[:8])
wh[0, 1] = old-eps
minus, _ = loss_grad(X[:8], Y[:8])
wh[0, 1] = old
np.testing.assert_allclose(g[1][0, 1],
    (plus-minus)/(2*eps), rtol=1e-4, atol=1e-7)

best, chosen, epoch = float("inf"), None, 0
for e in range(1, 81):
    order = rng.permutation(len(X))
    for j in range(0, len(X), 64):
        ids = order[j:j+64]
        _, gs = loss_grad(X[ids], Y[ids], True)
        norm = np.sqrt(sum(np.sum(z*z) for z in gs))
        for w, z in zip(params, gs):
            w -= .025*z*min(1., 1./max(norm, 1e-12))
    v, _ = loss_grad(V, A)
    if v < best:
        best, chosen, epoch = v, [p.copy() for p in params], e
for p, saved in zip(params, chosen):
    p[:] = saved
mse, _ = loss_grad(S, B)
baseline = np.sqrt(np.mean((S[:, -1, :]-B)**2))*sd
print("Gradient check: PASS")
print("Windows (train/val/test):", len(X), len(V), len(S))
print("Selected epoch:", epoch)
print("Validation RMSE:", f"{np.sqrt(best)*sd:.4f}")
print("Test RNN RMSE:", f"{np.sqrt(mse)*sd:.4f}")
print("Test persistence RMSE:", f"{baseline:.4f}")
