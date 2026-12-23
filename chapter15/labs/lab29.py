import numpy as np
from sklearn.cluster import KMeans

rng = np.random.default_rng(29)
N, d, nlist, k = 4096, 16, 32, 10
X = rng.normal(size=(N,d)).astype(np.float32)
tenant = rng.integers(0,4,size=N)
queries = rng.normal(size=(80,d)).astype(np.float32)
scope = rng.integers(0,4,size=len(queries))

km = KMeans(n_clusters=nlist, n_init=3, random_state=29)
labels = km.fit_predict(X)
centers = km.cluster_centers_

def nearest(q, ids, limit):
    if len(ids) == 0:
        return np.array([],dtype=int)
    dis = np.sum((X[ids]-q)**2,axis=1)
    order = np.lexsort((ids, dis))
    return ids[order[:limit]]

def scoped_exact(q, t):
    eligible = np.flatnonzero(tenant==t)
    return nearest(q,eligible,k), len(eligible)

def ivf(q,t,nprobe):
    cd = np.sum((centers-q)**2,axis=1)
    cells = np.argsort(cd,kind="stable")[:nprobe]
    # Apply scope before selecting top-k among candidates.
    ids = np.flatnonzero(np.isin(labels,cells) & (tenant==t))
    return nearest(q,ids,k), len(ids)

def recall(gold, found):
    return len(set(gold)&set(found))/len(gold)

gold = [scoped_exact(q,t) for q,t in zip(queries,scope)]
print("Mean scoped flat candidates:",
      round(np.mean([n for _,n in gold]),1))
history = []
for p in (1,4,8,16,32):
    recs, counts = [], []
    for q,t,(g,_) in zip(queries,scope,gold):
        got,c = ivf(q,t,p)
        assert np.all(tenant[got]==t)
        recs.append(recall(g,got))
        counts.append(c)
        if p == nlist:
            assert np.array_equal(g,got)
    history.append(np.mean(recs))
    print(f"nprobe={p:2}: recall={np.mean(recs):.3f}, "
          f"mean candidates={np.mean(counts):.1f}")
assert np.all(np.diff(history)>=-1e-12)

# Insecure architecture contrast: filter a global top-k
# inside trusted code only; never expose global results.
post = []
for q,t,(g,_) in zip(queries,scope,gold):
    global_top = nearest(q,np.arange(N),k)
    filtered = global_top[tenant[global_top]==t]
    post.append(recall(g,filtered))
print("Global top-k then filter recall:", round(np.mean(post),3))
assert np.mean(post)<1.0
print("Full probes equal scoped exact; checks: PASS")
