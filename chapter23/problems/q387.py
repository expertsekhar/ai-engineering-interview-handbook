def dedup(records):
    seen = set()
    out = []
    for record in records:
        key = record["id"]
        if key not in seen:
            seen.add(key)
            out.append(record)
    return out

rows = [{"id": "a", "v": 1}, {"id": "b", "v": 3},
        {"id": "a", "v": 9}]
assert dedup(rows) == rows[:2]
assert dedup([]) == []
assert len(dedup([rows[0]] * 4)) == 1
