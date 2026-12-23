import itertools
import numpy as np

rng = np.random.default_rng(11)
V, D, T = 24, 24, 8
# BOS=0, SEP=1, EOS=2. Triples use disjoint ranges.
rows = np.array([[0,a,b,c,1,a,b,c,2]
    for a,b,c in itertools.product(range(3,9), range(9,14),
                                   range(14,24))])
rng.shuffle(rows)
train, val, test = rows[:240], rows[240:270], rows[270:]
assert len({tuple(r) for r in rows}) == 300

def init(*shape):
    return rng.normal(0, .15, shape)

E, P = init(V, D), init(T, D)
Wq, Wk, Wv, Wo = init(D,D), init(D,D), init(D,D), init(D,V)
params = [E, P, Wq, Wk, Wv, Wo]
m = [np.zeros_like(w) for w in params]
v = [np.zeros_like(w) for w in params]
scale = np.sqrt(D)

def softmax(a):
    e = np.exp(a - a.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)

def forward(ids):
    n = ids.shape[1]
    x = E[ids] + P[:n]
    q, k, v = x@Wq, x@Wk, x@Wv
    mask = np.tril(np.ones((n,n), bool))
    a = softmax(np.where(mask, q@k.swapaxes(-1,-2)/scale,
                         -np.inf))
    h = x + a@v
    logits = h@Wo
    return logits, (x,q,k,v,a,h)

def loss_grad(seq, grad=False):
    ids, targets = seq[:,:-1], seq[:,1:]
    logits, (x,q,k,v,a,h) = forward(ids)
    probs = softmax(logits)
    onehot = np.eye(V)[targets]
    # Stable CE via log-sum-exp, without clipping.
    z = logits - logits.max(axis=-1, keepdims=True)
    loss = np.mean(np.log(np.exp(z).sum(-1))
                   - (onehot*z).sum(-1))
    if not grad:
        return float(loss)
    d = (probs-onehot)/targets.size
    dWo = h.reshape(-1,D).T @ d.reshape(-1,V)
    dh = d@Wo.T
    da = dh@v.swapaxes(-1,-2)
    dv = a.swapaxes(-1,-2)@dh
    ds = a*(da-(a*da).sum(-1,keepdims=True))
    dq = ds@k/scale
    dk = ds.swapaxes(-1,-2)@q/scale
    flat = x.reshape(-1,D)
    dWq = flat.T@dq.reshape(-1,D)
    dWk = flat.T@dk.reshape(-1,D)
    dWv = flat.T@dv.reshape(-1,D)
    dx = dh + dq@Wq.T + dk@Wk.T + dv@Wv.T
    dE = np.zeros_like(E)
    np.add.at(dE, ids, dx)
    dP = dx.sum(axis=0)
    return float(loss), [dE,dP,dWq,dWk,dWv,dWo]

# Check one attention weight before training.
_, g = loss_grad(train[:4], True)
w = Wq[0,0]
Wq[0,0] = w+1e-5
plus = loss_grad(train[:4])
Wq[0,0] = w-1e-5
minus = loss_grad(train[:4])
Wq[0,0] = w
np.testing.assert_allclose((plus-minus)/2e-5, g[2][0,0],
                           atol=1e-7, rtol=1e-4)

initial = loss_grad(test)
step, best = 0, np.inf
for epoch in range(120):
    order = rng.permutation(len(train))
    for batch in np.array_split(order, 5):
        _, grads = loss_grad(train[batch], True)
        step += 1
        for i,(w,g) in enumerate(zip(params,grads)):
            m[i] = .9*m[i] + .1*g
            v[i] = .999*v[i] + .001*g*g
            mh = m[i]/(1-.9**step)
            vh = v[i]/(1-.999**step)
            w -= .01*mh/(np.sqrt(vh)+1e-8)
    score = loss_grad(val)
    if score < best:
        best, best_epoch = score, epoch+1
        saved = [w.copy() for w in params]
for w,s in zip(params,saved):
    w[:] = s
final = loss_grad(test)
assert final < initial
# Separate check: changing a future input cannot change prefix logits.
base = test[:1,:-1].copy()
alt = base.copy()
alt[:,5:] = [6,10,15]
np.testing.assert_allclose(forward(base)[0][:,:5],
                           forward(alt)[0][:,:5])
print("Parameters:", sum(w.size for w in params))
print("Train / val / test:", len(train),len(val),len(test))
print("Grad check, future isolation: PASS")
print("Best epoch:", best_epoch)
print("Test NLL before / after:", round(initial,4),round(final,4))
print("Test perplexity:", round(np.exp(final),3))

# Greedy rollout from previously unseen triples.
def generate(prefix, count):
    ids = [int(i) for i in prefix]
    for _ in range(count):
        if len(ids) > T or ids[-1] == 2:
            break
        logits,_ = forward(np.array([ids]))
        ids.append(int(logits[0,-1].argmax()))
    return ids

correct = sum(generate(r[:5],4) == r.tolist() for r in test)
print("Exact held-out continuations:",correct,"/",len(test))
print("Example prefix:", test[0,:5].tolist())
print("Generated:",generate(test[0,:5],4))
print("Expected:",test[0].tolist())
