import numpy as np
from lab18 import attention, split_heads, merge_heads

rng = np.random.default_rng(12)
D, H, F, LAYERS, VOCAB, MAX_T = 8, 2, 16, 2, 17, 32

def mat(a, b):
    return rng.normal(0, .2, size=(a, b))

embedding = mat(VOCAB, D)
position = mat(MAX_T, D)
blocks = []
for _ in range(LAYERS):
    blocks.append([mat(D, D) for _ in range(4)]
                  + [mat(D, F), mat(F, D)])
lm = mat(D, VOCAB)

def norm(x):
    mean = x.mean(axis=-1, keepdims=True)
    var = ((x-mean)**2).mean(axis=-1, keepdims=True)
    return (x-mean)/np.sqrt(var + 1e-5)

def decoder(ids, cache=None):
    # ids: (B,T_new); caches hold K,V per layer.
    past = 0 if cache is None else cache[0][0].shape[2]
    t = ids.shape[1]
    assert past+t <= MAX_T
    x = embedding[ids] + position[past:past+t]
    new_cache = []
    q_positions = past + np.arange(t)
    k_positions = np.arange(past+t)
    allowed = k_positions[None, :] <= q_positions[:, None]
    for i, (wq,wk,wv,wo,w1,w2) in enumerate(blocks):
        z = norm(x)
        q, k, v = [split_heads(z @ w, H)
                   for w in (wq, wk, wv)]
        if cache is not None:
            old_k, old_v = cache[i]
            k = np.concatenate([old_k, k], axis=2)
            v = np.concatenate([old_v, v], axis=2)
        a, _ = attention(q, k, v, allowed)
        x = x + merge_heads(a) @ wo
        x = x + np.maximum(norm(x) @ w1, 0) @ w2
        new_cache.append((k, v))
    return norm(x) @ lm, new_cache

ids = np.array([[2, 5, 7, 11, 3, 4]])
full, _ = decoder(ids)
cache, pieces = None, []
for j in range(ids.shape[1]):
    logits, cache = decoder(ids[:, j:j+1], cache)
    pieces.append(logits)
incremental = np.concatenate(pieces, axis=1)
np.testing.assert_allclose(full, incremental, atol=1e-10)

# Prefill three tokens, then append a three-token chunk.
prefix, c0 = decoder(ids[:, :3])
later, c1 = decoder(ids[:, 3:], c0)
np.testing.assert_allclose(full,
    np.concatenate([prefix, later], axis=1), atol=1e-10)
# Changed future tokens cannot change prefix logits.
alt_ids = ids.copy()
alt_ids[:, 3:] = [1, 9, 8]
alt, _ = decoder(alt_ids)
np.testing.assert_allclose(full[:, :3], alt[:, :3])

nbytes = sum(k.nbytes+v.nbytes for k,v in cache)
expected = 2*LAYERS*len(ids)*H*ids.shape[1]*(D//H)*8
assert nbytes == expected
print("Full logits shape:", full.shape)
print("Token-wise + chunk-wise equivalence: PASS")
print("Future isolation: PASS")
print("Max absolute diff:", f"{np.abs(full-incremental).max():.2e}")
print("KV bytes (float64):", nbytes, "expected:", expected)
