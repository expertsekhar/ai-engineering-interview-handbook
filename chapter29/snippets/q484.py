from math import fsum

def rates(shards):
    seen = set()
    total_good = total_count = 0
    valid_rates = []
    for key, good, count in shards:
        if key in seen:
            raise ValueError("duplicate shard")
        if (type(good) is not int or type(count) is not int
                or not 0 <= good <= count):
            raise ValueError("invalid counts")
        seen.add(key)
        total_good += good
        total_count += count
        if count:
            valid_rates.append(good / count)
    micro = total_good/total_count if total_count else None
    macro = fsum(valid_rates)/len(valid_rates) if valid_rates else None
    return micro, macro

rows = [("A", 90, 100), ("B", 1, 10), ("C", 0, 0)]
assert rates(rows) == (91/110, .5)
assert rates([]) == (None, None)
try:
    rates([("A", 2, 1)])
except ValueError:
    pass
else:
    raise AssertionError("bad counts accepted")
print("PASS Q484", rates(rows))
