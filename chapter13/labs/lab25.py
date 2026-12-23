import json
from collections import Counter

FIELDS = {"status", "value", "sources"}

def unique_pairs(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError("Duplicate key")
        out[k] = v
    return out

def reject_constant(_):
    raise ValueError("Invalid JSON constant")

def validate(raw, allowed):
    try:
        o = json.loads(raw, object_pairs_hook=unique_pairs,
                       parse_constant=reject_constant)
    except (ValueError, TypeError):
        return "parse", None
    if not isinstance(o, dict) or set(o) != FIELDS:
        return "schema", None
    status, value, ids = o["status"], o["value"], o["sources"]
    if not isinstance(ids, list):
        return "schema", None
    if status == "unknown":
        return ("ok", o) if value is None and ids == [] else ("schema", None)
    if status != "answer" or not isinstance(value, str):
        return "schema", None
    if len(ids) != 1 or not isinstance(ids[0], str):
        return "schema", None
    if ids[0] not in allowed or allowed[ids[0]] != value:
        return "evidence", None
    return "ok", o

def answer(value, source):
    return json.dumps({"status":"answer", "value":value,
                       "sources":[source]})

unknown = '{"status":"unknown","value":null,"sources":[]}'
# Each row: ID, expected value, allowed source values,
# recorded/simulated baseline and candidate responses.
cases = [
    ("regular", "14 days", {"P1":"14 days"},
     answer("14 days","P1"), answer("14 days","P1")),
    ("missing", None, {},
     answer("30 days","P9"), unknown),
    ("malformed", "blue", {"P2":"blue"},
     "The answer is blue.", answer("blue","P2")),
    ("wrong_value", "2 hours", {"P3":"2 hours"},
     answer("5 hours","P3"), answer("2 hours","P3")),
    ("conflict", None, {"P4":"yes","P5":"no"},
     answer("yes","P4"), unknown),
    ("valid_but_wrong", "basic", {"P6":"basic","P7":"pro"},
     answer("basic","P6"), answer("pro","P7")),
]

def grade(raw, expected, allowed):
    stage, parsed = validate(raw, allowed)
    if stage != "ok":
        return stage
    return "pass" if parsed["value"] == expected else "task"

scores = [Counter(), Counter()]
paired = Counter()
for name, gold, evidence, old, new in cases:
    a = grade(old, gold, evidence)
    b = grade(new, gold, evidence)
    scores[0][a] += 1
    scores[1][b] += 1
    paired[(a == "pass", b == "pass")] += 1
    print(f"{name}: {a} -> {b}")

assert scores[0]["pass"] == 2 and scores[1]["pass"] == 5
assert paired[(False, True)] == 4
assert paired[(True, False)] == 1
assert grade('{"status":"answer","status":"unknown",'
             '"value":null,"sources":[]}', None, {}) == "parse"
assert grade('{"status":"unknown","value":null,'
             '"sources":[],"extra":0}', None, {}) == "schema"
print("Baseline / candidate:", scores[0]["pass"], scores[1]["pass"])
print("Improved / regressed:", paired[(False, True)], paired[(True, False)])
regressions = paired[(True, False)]
decision = "REJECT" if regressions else "PASS"
assert decision == "REJECT"
print("No-regression release gate:", decision)
