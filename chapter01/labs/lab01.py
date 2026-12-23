import re

KEYWORDS = {
    "billing": {"invoice", "charge", "payment"},
    "access": {"login", "password", "reset"},
    "delivery": {"shipping", "delivery", "status"},
}

def route(text):
    tokens = set(re.findall(r"[a-z]+", text.lower()))
    scores = {k: len(tokens & v) for k, v in KEYWORDS.items()}
    best = max(scores.values())
    leaders = [k for k, v in scores.items() if v == best]
    return leaders[0] if best > 0 and len(leaders) == 1 else "review"

cases = [
    ("Duplicate invoice charge", "billing"),
    ("Cannot reset login password", "access"),
    ("Shipping delivery status", "delivery"),
    ("Unknown request", "review"),
    ("Invoice login issue", "review"),
    ("Payment failed", "billing"),
    ("Refund please", "billing"),
    ("Late delivery", "delivery"),
]

predictions = [route(text) for text, _ in cases]
correct = sum(p == label for p, (_, label) in zip(predictions, cases))
print(f"Accuracy: {correct}/{len(cases)} = {correct/len(cases):.1%}")
print(f"Review cases: {predictions.count('review')}")
for (text, label), pred in zip(cases, predictions):
    if pred != label:
        print(f"Mismatch: {text!r}: expected {label}, got {pred}")

assert route("unrecognized") == "review"
assert route("invoice login") == "review"
assert route("INVOICE") == "billing"
