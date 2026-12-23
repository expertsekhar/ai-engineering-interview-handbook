def validate_action(obj, permitted_ids):
    # Proposal only; not execution authorization.
    if not isinstance(obj, dict):
        raise ValueError("object required")
    if set(obj) != {"action", "case_id", "priority"}:
        raise ValueError("unexpected or missing field")
    if obj["action"] != "set_priority":
        raise ValueError("unknown action")
    case = obj["case_id"]
    if type(case) is not str or case not in permitted_ids:
        raise ValueError("case not permitted")
    p = obj["priority"]
    if type(p) is not int or not 1 <= p <= 3:
        raise ValueError("priority out of range")
    return {"action": "set_priority", "case_id": case,
            "priority": p}

good = {"action":"set_priority", "case_id":"C1", "priority":2}
assert validate_action(good, {"C1"}) == good
try:
    validate_action(dict(good, priority=True), {"C1"})
except ValueError:
    pass
else:
    raise AssertionError("Boolean accepted")
print("PASS Q469")
