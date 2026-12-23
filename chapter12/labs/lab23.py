import numpy as np

# Uniform symmetric-ish 16-level teaching codebook.
# NF4 uses a different, non-uniform codebook.
levels = np.linspace(-1, 1, 16)
group = 32

def pack4(w):
    blocks = w.reshape(-1, group)
    scales = np.max(np.abs(blocks), axis=1)
    safe = np.where(scales == 0, 1., scales)
    norm = blocks / safe[:, None]
    ids = np.argmin(
        np.abs(norm[..., None] - levels), axis=-1
    ).astype(np.uint8).ravel()
    packed = ids[0::2] | (ids[1::2] << 4)
    return packed, scales.astype(np.float32)

def unpack4(packed, scales, shape):
    ids = np.empty(packed.size * 2, dtype=np.uint8)
    ids[0::2] = packed & 15
    ids[1::2] = packed >> 4
    blocks = levels[ids].reshape(-1, group)
    return (blocks * scales[:, None]).reshape(shape)

rng = np.random.default_rng(23)
d, k, r = 64, 32, 4
W = rng.normal(0, .1, (k, d)).astype(np.float32)
packed, scales = pack4(W)
assert packed.nbytes == W.size // 2
Wq = unpack4(packed, scales, W.shape)
Wq.setflags(write=False)
frozen = Wq.copy()
U = rng.normal(0, .3, (k, r))
V = rng.normal(0, .3, (r, d))
teacher = W + U @ V

def data(n):
    x = rng.normal(size=(n, d))
    return x, x @ teacher.T

x, y = data(384)
val, vy = data(96)
test, ty = data(96)
A = rng.normal(0, .04, (r, d))
B = np.zeros((k, r))

def predict(x):
    return x @ Wq.T + (x @ A.T) @ B.T

def mse(x, y):
    return np.mean((predict(x)-y)**2)

before = mse(test, ty)
best = np.inf
for epoch in range(650):
    z = x @ A.T
    err = 2 * (predict(x)-y) / y.size
    gB = err.T @ z
    gA = (err @ B).T @ x
    B -= .18 * gB
    A -= .18 * gA
    score = mse(val, vy)
    if score < best:
        best = score
        saved = A.copy(), B.copy()
A, B = saved
after = mse(test, ty)

zero_pack, zero_scales = pack4(np.zeros_like(W))
assert np.all(unpack4(zero_pack, zero_scales, W.shape) == 0)
assert np.array_equal(Wq, frozen)
assert after < before * .1
assert np.allclose(predict(test), test @ (Wq+B@A).T)
print("Original FP32 base bytes:", W.nbytes)
print("Packed bytes + scale bytes:", packed.nbytes, scales.nbytes)
print("Quantized weight RMSE:", round(np.sqrt(np.mean((Wq-W)**2)), 6))
print("Trainable adapter parameters:", A.size+B.size)
print("Initial / final test MSE:", round(before, 6), round(after, 6))
print("Zero block, frozen base and merge checks: PASS")
