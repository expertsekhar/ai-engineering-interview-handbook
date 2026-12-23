import json
import re
from collections import Counter

lines = [
    '{"id":"T1","text":"Reset password"}',
    '{"id":"T2","text":"Check delivery status"}',
    '{"id":"T1","text":"Duplicate message"}',
    '{"id":"T3","text":"Reset login password"}',
    '{"id":"T4","text":"   "}',
    'not valid JSON',
]
seen, words, rejected = set(), Counter(), Counter()
accepted = []
for line in lines:
    try:
        row = json.loads(line)
    except json.JSONDecodeError:
        rejected["invalid_json"] += 1
        continue
    if not isinstance(row, dict):
        rejected["invalid_record"] += 1
        continue
    key, text = row.get("id"), row.get("text")
    if not isinstance(key, str) or not key.strip() or not (
        isinstance(text, str) and text.strip()
    ):
        rejected["invalid_record"] += 1
        continue
    key = key.strip()
    if key in seen:
        rejected["duplicate_id"] += 1
        continue
    seen.add(key)
    accepted.append(key)
    words.update(re.findall(r"[a-z]+", text.lower()))

print("Accepted:", accepted)
print("Rejected:", dict(sorted(rejected.items())))
print("Top tokens:", sorted(words.items(), key=lambda x: (-x[1], x[0]))[:3])
assert accepted == ["T1", "T2", "T3"]
assert sum(rejected.values()) == 3 and words["password"] == 2
