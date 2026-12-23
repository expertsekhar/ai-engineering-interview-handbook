from heapq import heapify, heappop, heappush, heapreplace
from math import ceil
from collections import Counter

def simulate(requests, workers, max_queue, deadline):
    # Worker availability and future queue starts in ms.
    free = [0] * workers
    heapify(free)
    pending = []
    outcomes = Counter()
    latencies = []

    for arrival, duration in sorted(requests, key=lambda r: r[0]):
        while pending and pending[0] <= arrival:
            heappop(pending)
        start = max(arrival, free[0])
        finish = start + duration

        if start > arrival and len(pending) >= max_queue:
            outcomes["queue_full"] += 1
            continue
        if finish - arrival > deadline:
            outcomes["deadline"] += 1
            continue

        heapreplace(free, finish)
        if start > arrival:
            heappush(pending, start)
        latencies.append(finish-arrival)
        outcomes["accepted"] += 1

    ordered = sorted(latencies)
    p95 = ordered[ceil(.95*len(ordered))-1] if ordered else None
    return outcomes, p95

requests = [(0, 400)] + [(0, 100)] * 8
requests += [(100, 100)] * 2 + [(200, 100)] * 2
assert len(requests) == 13

for workers in (2, 4):
    counts, p95 = simulate(requests, workers, 2, 350)
    print(f"{workers} workers: accepted={counts['accepted']}, "
          f"queue_full={counts['queue_full']}, "
          f"deadline={counts['deadline']}, p95={p95} ms")
    assert sum(counts.values()) == len(requests)
    assert p95 <= 350

base, base95 = simulate(requests, 2, 2, 350)
scaled, scaled95 = simulate(requests, 4, 2, 350)
assert base["accepted"] == 8 and base["queue_full"] == 4
assert scaled["accepted"] == 10 and scaled["queue_full"] == 2
assert base["deadline"] == scaled["deadline"] == 1
assert base95 == scaled95 == 200

# Lower deadline rejects the planned queued requests.
tight, tight95 = simulate(requests, 2, 2, 150)
print("Tight deadline:", dict(tight), "p95=", tight95)
assert tight["deadline"] > base["deadline"]
assert tight95 <= 150
print("PASS: load shedding and deadline invariants")
