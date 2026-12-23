from collections import Counter, defaultdict
from math import log

def tokens(text):
    return text.casefold().split()

class Index:
    def __init__(self, docs):
        self.length = {}
        self.postings = defaultdict(dict)
        for doc, text in docs.items():
            terms = tokens(text)
            self.length[doc] = len(terms)
            for term, tf in Counter(terms).items():
                self.postings[term][doc] = tf
        self.n = len(docs)
        self.avg = sum(self.length.values()) / max(self.n, 1)

    def rank(self, query, k=3, k1=1.2, b=.75):
        if k <= 0 or k1 <= 0 or not 0 <= b <= 1:
            raise ValueError("invalid ranking parameters")
        if self.avg == 0:
            return []
        scores = defaultdict(float)
        for term in sorted(set(tokens(query))):
            postings = self.postings.get(term, {})
            df = len(postings)
            idf = log(1 + (self.n-df+.5)/(df+.5))
            for doc, tf in postings.items():
                norm = 1-b + b*self.length[doc]/self.avg
                scores[doc] += idf * tf*(k1+1)/(tf+k1*norm)
        ranked = sorted(scores, key=lambda d: (-scores[d], d))
        return ranked[:k]

def evaluate(index, queries, k=2):
    if not queries or k <= 0:
        raise ValueError("nonempty queries and positive k")
    precisions, recalls, rr = [], [], []
    for query, expected in queries:
        got = index.rank(query, k)
        hits = len(set(got) & expected)
        precisions.append(hits / k)
        recalls.append(hits / len(expected) if expected else 0)
        first = next((i for i, d in enumerate(got, 1)
                      if d in expected), None)
        rr.append(1/first if first else 0)
        print(query, "->", got)
    n = len(queries)
    return sum(precisions)/n, sum(recalls)/n, sum(rr)/n

docs = {"d1": "vector search vector indexing",
        "d2": "search query retrieval",
        "d3": "model training",
        "d4": ""}
idx = Index(docs)
assert idx.rank("unknown") == []
assert Index({}).rank("search") == []
assert idx.rank("VECTOR SEARCH", 2) == ["d1", "d2"]
assert idx.rank("model", 2) == ["d3"]

scores = evaluate(idx, [("vector search", {"d1", "d2"}),
                        ("model", {"d3"})])
assert scores == (.75, 1.0, 1.0)
print("P@2=%.2f R@2=%.2f MRR@2=%.2f" % scores)
print("PASS: sparse search and retrieval evaluation")
