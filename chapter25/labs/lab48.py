from math import ceil

def simulate(arrivals, batch_cap, wait_ms):
    """Single-worker FIFO, equal-size requests, deterministic."""
    assert arrivals and arrivals == sorted(arrivals)
    assert batch_cap >= 1 and wait_ms >= 0
    i, free = 0, 0
    done, batches = [], []
    while i < len(arrivals):
        start = max(free, arrivals[i])
        limit = start + wait_ms
        # If batch fills before deadline, start immediately.
        last = i + batch_cap - 1
        if last < len(arrivals) and arrivals[last] <= limit:
            start = max(start, arrivals[last])
        else:
            start = limit
        j = i
        while (j < len(arrivals) and j-i < batch_cap
               and arrivals[j] <= start):
            j += 1
        service = 12 + 4*(j-i)   # hypothetical milliseconds
        free = start + service
        done.extend(free-a for a in arrivals[i:j])
        batches.append((start, free, j-i))
        i = j
    assert len(done) == len(arrivals)
    return done, batches

def summarize(arrivals, cap, wait):
    lat, batches = simulate(arrivals, cap, wait)
    p95 = sorted(lat)[ceil(.95*len(lat))-1]
    elapsed = batches[-1][1] - arrivals[0]
    rate = 1000*len(lat)/elapsed
    busy = sum(end-start for start, end, _ in batches)
    return p95, rate, len(batches), busy

arrivals = [100*g + 5*i for g in range(10)
            for i in range(8)]
slo = 60
results = []
for cap, wait in [(1,0), (4,0), (4,15), (8,35)]:
    p95, rate, batches, busy = summarize(arrivals, cap, wait)
    results.append((cap, wait, p95, rate, batches, busy))
    print(f"{cap:>3} {wait:>3} {p95:>4} {rate:>7.1f} "
          f"{batches:>5} {busy:>5} {p95 <= slo}")
assert results[0][2] > slo
eligible = [r for r in results if r[2] <= slo]
winner = min(eligible, key=lambda r: r[5])
print("Selected cap/wait:", winner[:2])
assert winner[:2] == (4,15)
assert simulate([0],4,15)[0] == [31]
assert simulate([0,0,0,0],4,15)[0] == [28]*4
print("PASS: request conservation, SLO and boundary checks")
