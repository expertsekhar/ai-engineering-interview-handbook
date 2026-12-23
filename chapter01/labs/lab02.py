from math import ceil

# expected, baseline, candidate, candidate latency in ms
records = [
    ("billing", "billing", "billing", 115),
    ("access", "access", "access", 160),
    ("delivery", "delivery", "delivery", 120),
    ("review", "review", "billing", 140),
    ("billing", "review", "billing", 210),
    ("access", "access", "access", 105),
    ("delivery", "review", "delivery", 240),
    ("review", "review", "review", 520),
    ("billing", "billing", "billing", 180),
    ("access", "access", "access", 190),
]

n = len(records)
baseline = sum(e == b for e, b, _, _ in records) / n
candidate = sum(e == c for e, _, c, _ in records) / n
latencies = sorted(ms for _, _, _, ms in records)
p95 = latencies[ceil(0.95 * n) - 1]
missed_review = sum(e == "review" and c != "review"
                    for e, _, c, _ in records)

gate = (candidate >= 0.90 and candidate >= baseline
        and p95 <= 500 and missed_review == 0)
print(f"Baseline accuracy: {baseline:.0%}")
print(f"Candidate accuracy: {candidate:.0%}")
print(f"Candidate p95: {p95} ms")
print(f"Missed review: {missed_review}")
print("Release:", "PASS" if gate else "BLOCK")
assert candidate == 0.9 and baseline == 0.8
assert p95 == 520 and missed_review == 1 and not gate
