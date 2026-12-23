import re
from math import fsum

DOCS = {
    "leave": "annual leave vacation days policy",
    "expense": "expense reimbursement receipts policy",
    "password": "password reset account access",
    "travel": "business travel booking approval",
}
ALIASES = {"holiday": "vacation", "refund": "reimbursement",
           "credential": "password", "trip": "travel"}

DEV = [
    ("holiday days", {"leave"}),
    ("refund receipts", {"expense"}),
    ("weather tomorrow", set()),
]
TEST = [
    ("credential reset", {"password"}),
    ("trip approval", {"travel"}),
    ("expense policy", {"expense"}),
    ("cafeteria menu", set()),
]

def words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))

INDEX = {key: words(text) for key, text in DOCS.items()}

def retrieve(query, expand, threshold, k=2):
    tokens = words(query)
    if expand:
        tokens = {ALIASES.get(x, x) for x in tokens}
    if not tokens:
        return []
    scores = [(len(tokens & terms)/len(tokens), key)
              for key, terms in INDEX.items()]
    ranked = sorted(scores, key=lambda pair: (-pair[0], pair[1]))
    return [key for score, key in ranked
            if score > 0 and score >= threshold][:k]

def evaluate(cases, expand, threshold):
    recalls, reciprocal = [], []
    wrong_answer = unanswerable = 0
    for query, relevant in cases:
        ranked = retrieve(query, expand, threshold)
        if not relevant:
            unanswerable += 1
            wrong_answer += bool(ranked)
            continue
        recalls.append(len(set(ranked) & relevant)/len(relevant))
        first = next((i for i, key in enumerate(ranked, 1)
                      if key in relevant), None)
        reciprocal.append(1/first if first else 0)
    if not recalls or not unanswerable:
        raise ValueError("need both query populations")
    return (fsum(recalls)/len(recalls),
            fsum(reciprocal)/len(reciprocal),
            wrong_answer/unanswerable)

def passes(metrics):
    recall, mrr, false_retrieval = metrics
    return recall >= .9 and mrr >= .9 and false_retrieval == 0

# Select on DEV, freeze before TEST.
configs = [(False, 1.0), (True, 1.0)]
for config in configs:
    print("DEV", config, evaluate(DEV, *config))
eligible = [c for c in configs if passes(evaluate(DEV, *c))]
assert eligible == [(True, 1.0)]
chosen = eligible[0]
metrics = evaluate(TEST, *chosen)
print("BASELINE TEST", evaluate(TEST, False, 1.0))
print("SELECTED TEST", chosen, metrics)
assert passes(metrics)
assert retrieve("", True, 1.0) == []
assert retrieve("cafeteria menu", True, 1.0) == []
assert retrieve("credential reset", True, 1.0)[0] == "password"
print("PASS: development selection and held-out gate")
