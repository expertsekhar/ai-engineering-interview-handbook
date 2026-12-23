import math
import re
from collections import Counter

def tokens(text):
    return re.findall(r"\b\w+\b", text.lower())

def chunks(doc):
    # Each nonempty line is a paragraph in this fixture.
    for n, m in enumerate(re.finditer(r"[^\n]+", doc["text"])):
        yield {"id": f'{doc["id"]}@{doc["rev"]}:{n}',
               "text": m.group(), "start": m.start(),
               "end": m.end(), "doc": doc["id"]}

def allowed_chunks(docs, tenant):
    # Tenant derives from authenticated server state.
    return [p for d in docs
            if d["tenant"] == tenant and d["active"]
            for p in chunks(d)]

def bm25(query, passages, k=3, k1=1.2, b=.75):
    if not passages:
        return []
    bags = [Counter(tokens(p["text"])) for p in passages]
    N = len(bags)
    avg = sum(map(lambda x: sum(x.values()), bags)) / N
    if avg == 0:
        return []
    q = set(tokens(query))
    df = Counter(t for bag in bags for t in bag)
    scored = []
    for p, bag in zip(passages, bags):
        norm = k1 * (1-b + b*sum(bag.values())/avg)
        score = 0.
        for t in sorted(q):
            f = bag[t]
            if f:
                idf = math.log1p((N-df[t]+.5)/(df[t]+.5))
                score += idf * f*(k1+1)/(f+norm)
        if score > 0:
            scored.append((p["id"], score))
    return sorted(scored, key=lambda x: (-x[1], x[0]))[:k]

def extract(query, passages):
    ranked = bm25(query, passages, k=1)
    if not ranked:
        return {"status": "unknown"}
    hit = next(p for p in passages if p["id"] == ranked[0][0])
    return {"status": "evidence", "quote": hit["text"],
            "source": hit["id"], "start": hit["start"],
            "end": hit["end"]}

DOCS = [
    {"id":"P", "rev":2, "tenant":"A", "active":True,
     "text":"Refund deadline: 14 days.\nDelivery: 3 days."},
    {"id":"I", "rev":1, "tenant":"A", "active":True,
     "text":"Invoice disputes: contact billing."},
    {"id":"P", "rev":1, "tenant":"A", "active":False,
     "text":"Refund deadline: 30 days."},
    {"id":"B", "rev":1, "tenant":"B", "active":True,
     "text":"Refund deadline: 90 days."},
]

def main():
    passages = allowed_chunks(DOCS, "A")
    hit = extract("refund deadline", passages)
    assert hit["source"] == "P@2:0"
    assert hit["quote"] == "Refund deadline: 14 days."
    original = DOCS[0]["text"]
    assert original[hit["start"]:hit["end"]] == hit["quote"]
    assert extract("astronomy", passages)["status"] == "unknown"
    assert extract("refund", [])["status"] == "unknown"
    assert all(p["id"] != "P@1:0" for p in passages)
    assert all(p["doc"] != "B" for p in passages)
    print("Authorized chunks:", [p["id"] for p in passages])
    print("Extracted evidence:", hit["quote"])
    print("Citation:", hit["source"], hit["start"], hit["end"])
    print("Scope, revision, span and no-match checks: PASS")

if __name__ == "__main__":
    main()
