def latest(records):
    result = {}
    seen = {}
    for key, version, payload in records:
        identity = (key, version)
        if identity in seen and seen[identity] != payload:
            raise ValueError("conflicting version")
        seen[identity] = payload
        old = result.get(key)
        if old is None or version > old[0]:
            result[key] = (version, payload)
    return result

rows = [("A", 2, "new"), ("B", 1, "b"),
        ("A", 1, "old"), ("A", 2, "new")]
assert latest(rows) == {"A": (2, "new"), "B": (1, "b")}
assert latest([]) == {}
try:
    latest([("A", 1, "x"), ("A", 1, "y")])
except ValueError:
    pass
else:
    raise AssertionError("conflict accepted")
print("PASS Q457")
