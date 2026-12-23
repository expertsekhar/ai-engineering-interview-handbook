from collections import deque

def topo(deps):
    users = {x: [] for x in deps}
    degree = {x: 0 for x in deps}
    for x, parents in deps.items():
        for parent in set(parents):
            if parent not in deps:
                raise ValueError("unknown dependency")
            users[parent].append(x)
            degree[x] += 1
    q = deque(x for x in degree if degree[x] == 0)
    out = []
    while q:
        x = q.popleft()
        out.append(x)
        for y in users[x]:
            degree[y] -= 1
            if degree[y] == 0:
                q.append(y)
    if len(out) != len(deps):
        raise ValueError("cycle")
    return out

assert topo({"a": [], "b": ["a"]}) == ["a", "b"]
assert topo({}) == []
