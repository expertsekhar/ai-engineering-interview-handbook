from collections import defaultdict
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize
from lab26 import bm25

# Already authorized, current passage snapshot.
TEXT = {
    "D1": "Refund return deadline fourteen days customer",
    "D2": "Return parcel shipping label delivery customer",
    "D3": "Payment invoice billing dispute finance",
    "D4": "Invoice purchase order billing approval finance",
    "D5": "Password login reset account access",
    "D6": "Account access locked login support password",
    "D7": "Shipping delivery tracking parcel dispatch",
    "D8": "Purchase approval manager authorization order",
}
P = [{"id":i, "text":t} for i,t in TEXT.items()]
ids = list(TEXT)
vec = TfidfVectorizer()
X = vec.fit_transform(TEXT.values())
# Dense classical latent semantic analysis (not neural).
svd = TruncatedSVD(n_components=4, random_state=7)
V = normalize(svd.fit_transform(X))

def latent(query, limit=3):
    q = vec.transform([query])
    if q.nnz == 0:
        return []
    z = normalize(svd.transform(q))[0]
    scores = V @ z
    pairs = [(i, float(s)) for i,s in zip(ids,scores)
             if s > 1e-8]
    return [i for i,_ in sorted(
        pairs, key=lambda p:(-p[1],p[0]))[:limit]]

def fusion(rankings, c=60):
    scores = defaultdict(float)
    for ranking in rankings:
        for rank, id_ in enumerate(ranking, start=1):
            scores[id_] += 1/(c+rank)
    return sorted(scores, key=lambda i:(-scores[i],i))

def metrics(order, gold, k=2):
    top = order[:k]
    recall = len(set(top) & gold)/len(gold)
    rr = next((1/r for r,i in enumerate(top,1)
               if i in gold), 0.)
    return recall, rr

cases = [
    ("refund deadline", {"D1"}),
    ("parcel tracking", {"D7"}),
    ("billing invoice", {"D3","D4"}),
    ("password locked", {"D5","D6"}),
    ("purchase authorization", {"D8"}),
    ("returns shipping", {"D2"}),
]
results = [[], [], []]
for q, gold in cases:
    a = [i for i,_ in bm25(q,P,k=3)]
    b = latent(q)
    h = fusion([a,b])
    for j, order in enumerate([a,b,h]):
        results[j].append(metrics(order,gold))
    print(q, "=>", ",".join(h[:2]))

assert latent("quasar") == [] and bm25("quasar",P) == []
assert fusion([["A","B"],["B","C"]])[0] == "B"
assert metrics(["x","a"], {"a","b"}) == (.5,.5)
for name, rows in zip(["BM25","LSA","RRF"], results):
    rec,mrr = np.mean(rows, axis=0)
    print(f"{name}: Recall@2={rec:.3f}, MRR@2={mrr:.3f}")
print("No-match, rank fusion and metric tests: PASS")
