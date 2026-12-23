from dataclasses import dataclass
from math import ceil

@dataclass(frozen=True)
class Workload:
    daily_requests: int = 864_000
    peak_multiplier: float = 5.0
    cache_hit: float = .20
    calls_per_miss: float = 1.25
    input_tokens: int = 1000
    output_tokens: int = 200

def model_load(w):
    average = w.daily_requests / 86_400
    peak = average * w.peak_multiplier
    misses = peak * (1 - w.cache_hit)
    return average, peak, misses * w.calls_per_miss

def replicas(peak_calls, per_replica, utilization,
             zones=3):
    # Uniform replicas across zones; survive one lost zone.
    per_zone = ceil(peak_calls /
                    (per_replica * utilization * (zones-1)))
    return per_zone * zones

def raw_vectors_gb(count, dims, bytes_per_dim=4):
    return count * dims * bytes_per_dim / 1e9

def daily_cost(w, input_per_million, output_per_million):
    calls = w.daily_requests * (1-w.cache_hit)
    calls *= w.calls_per_miss
    token_cost = (w.input_tokens * input_per_million
                  + w.output_tokens * output_per_million)
    return calls * token_cost / 1e6

w = Workload()
avg, peak, model = model_load(w)
fleet = replicas(model, 10, .70)
healthy_capacity = (fleet // 3) * 2 * 10 * .70
raw_gb = raw_vectors_gb(2_000_000, 768)
cost = daily_cost(w, 1, 4)

print(f"Request rate: avg={avg:g}, peak={peak:g}/s")
print(f"Peak inference calls: {model:g}/s")
print(f"Fleet: {fleet} replicas across 3 zones")
print(f"One-zone-loss capacity: {healthy_capacity:g}/s")
print(f"Raw vectors: {raw_gb:.3f} GB")
print(f"Illustrative daily model cost: ${cost:.2f}")

assert (avg, peak, model) == (10, 50, 50)
assert fleet == 12 and healthy_capacity >= model
assert abs(raw_gb - 6.144) < 1e-9
assert abs(cost - 1555.2) < 1e-8

# Stress scenario: cache misses all traffic.
cold = Workload(cache_hit=0)
cold_calls = model_load(cold)[2]
cold_fleet = replicas(cold_calls, 10, .70)
print(f"Cold cache: {cold_calls:g}/s, {cold_fleet} replicas")
assert cold_calls == 62.5 and cold_fleet == 15
print("PASS: sizing and cold-cache sensitivity")
