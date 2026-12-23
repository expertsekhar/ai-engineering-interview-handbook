from hashlib import sha256

def group_split(rows, test_percent=20):
    if not 0 <= test_percent <= 100:
        raise ValueError("invalid percentage")
    train, test = [], []
    for row in rows:
        key = row["group"].encode("utf-8")
        bucket = int.from_bytes(sha256(key).digest()[:8],
                                "big") % 100
        (test if bucket < test_percent else train).append(row)
    return train, test

rows = [{"group": str(i % 12), "v": i}
        for i in range(24)]
train, test = group_split(rows)
assert len(train) + len(test) == len(rows)
assert {r["group"] for r in train}.isdisjoint(
       {r["group"] for r in test})
assert group_split(rows, 0) == (rows, [])
