import numpy as np

def sigmoid(x):
    return 1 / (1 + np.exp(-np.clip(x, -60, 60)))

def lstm(x, lengths, w, h, c):
    # x: (B,T,D); w: (D+H,4H)
    states = []
    for t in range(x.shape[1]):
        gates = np.c_[x[:, t], h] @ w
        f, i, g, o = np.split(gates, 4, axis=1)
        f, i, o = map(sigmoid, (f, i, o))
        cand_c = f*c + i*np.tanh(g)
        cand_h = o*np.tanh(cand_c)
        valid = (t < lengths)[:, None]
        c = np.where(valid, cand_c, c)
        h = np.where(valid, cand_h, h)
        states.append(h.copy())
    return np.stack(states, axis=1), h, c

def gru_step(x, h, wz, wr, wn):
    z = sigmoid(np.c_[x, h] @ wz)
    r = sigmoid(np.c_[x, h] @ wr)
    n = np.tanh(np.c_[x, r*h] @ wn)
    return z*h + (1-z)*n

if __name__ == "__main__":
    rng = np.random.default_rng(7)
    x = rng.normal(size=(2, 5, 3))
    lengths = np.array([5, 3])
    h0 = np.zeros((2, 4))
    w = rng.normal(0, .2, (7, 16))
    seq, h, c = lstm(x, lengths, w, h0, h0)
    changed = x.copy()
    changed[1, 3:] += 1_000
    _, hc, cc = lstm(changed, lengths, w, h0, h0)
    np.testing.assert_allclose(h, hc)
    np.testing.assert_allclose(c, cc)
    np.testing.assert_allclose(h[1], seq[1, 2])
    short, hs, cs = lstm(x[1:2, :3],
        np.array([3]), w, h0[1:2], h0[1:2])
    np.testing.assert_allclose(h[1], hs[0])
    np.testing.assert_allclose(c[1], cs[0])
    weights = rng.normal(0, .2, (3, 7, 4))
    out = gru_step(x[:, 0], h0, *weights)
    assert out.shape == (2, 4)
    assert np.max(np.abs(out)) <= 1
    print("LSTM sequence shape:", seq.shape)
    print("LSTM final h/c:", h.shape, c.shape)
    print("Padding invariance: PASS")
    print("Unpadded equivalence: PASS")
    print("GRU shape and bound:", out.shape, "PASS")
