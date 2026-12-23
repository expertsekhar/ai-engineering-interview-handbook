import numpy as np

def attention(q, k, v, allowed=None):
    # q,k,v: (B, H, T, D_head); lengths may differ.
    scores = (q @ k.swapaxes(-1, -2)) / np.sqrt(q.shape[-1])
    if allowed is not None:
        mask = np.broadcast_to(allowed, scores.shape)
        if not np.all(mask.any(axis=-1)):
            raise ValueError("A query has no allowed keys")
        scores = np.where(mask, scores, -np.inf)
    shifted = scores - scores.max(axis=-1, keepdims=True)
    p = np.exp(shifted)
    p /= p.sum(axis=-1, keepdims=True)
    return p @ v, p

def split_heads(x, heads):
    b, t, d = x.shape
    assert d % heads == 0
    return x.reshape(b, t, heads, d//heads).transpose(0, 2, 1, 3)

def merge_heads(x):
    b, h, t, d = x.shape
    return x.transpose(0, 2, 1, 3).reshape(b, t, h*d)

def multihead(x, weights, heads, allowed):
    wq, wk, wv, wo = weights
    q, k, v = [split_heads(x @ w, heads)
               for w in (wq, wk, wv)]
    a, p = attention(q, k, v, allowed)
    return merge_heads(a) @ wo, p

if __name__ == "__main__":
    q = np.array([[[[1., 0.]]]])
    k = np.array([[[[1., 0.], [0., 1.]]]])
    v = np.array([[[[2., 0.], [0., 4.]]]])
    a, p = attention(q, k, v)
    w = 1/(1 + np.exp(-1/np.sqrt(2)))
    np.testing.assert_allclose(a[0, 0, 0], [2*w, 4*(1-w)])
    print("Worked example:", np.round(a.ravel(), 6))
    rng = np.random.default_rng(21)
    x = rng.normal(size=(2, 5, 8))
    ws = rng.normal(0, .2, size=(4, 8, 8))
    causal = np.tril(np.ones((5, 5), dtype=bool))
    out, p = multihead(x, ws, 2, causal)
    np.testing.assert_allclose(p.sum(axis=-1), 1.)
    assert np.all(p[..., ~causal] == 0.)
    changed = x.copy()
    changed[:, 3:] += 10
    alt, _ = multihead(changed, ws, 2, causal)
    np.testing.assert_allclose(out[:, :3], alt[:, :3])
    # Row with no allowed key must fail explicitly.
    try:
        attention(q, k, v, np.array([[False, False]]))
    except ValueError:
        pass
    else:
        raise AssertionError("Empty mask accepted")
    print("MHA output / weights:", out.shape, p.shape)
    print("Row sums, causal mask, future isolation: PASS")
    print("Fully masked row rejection: PASS")
