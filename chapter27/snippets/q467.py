from collections import deque

def topo(deps):
    pending = {job: len(set(ds)) for job, ds in deps.items()}
    following = {job: [] for job in deps}
    for job, ds in deps.items():
        for parent in set(ds):
            if parent not in deps:
                raise ValueError("unknown dependency")
            following[parent].append(job)
    queue = deque(job for job in deps if pending[job] == 0)
    order = []
    while queue:
        parent = queue.popleft()
        order.append(parent)
        for job in following[parent]:
            pending[job] -= 1
            if pending[job] == 0:
                queue.append(job)
    if len(order) != len(deps):
        raise ValueError("cycle")
    return order

assert topo({"parse": [], "index": ["parse"],
             "publish": ["index"]}) == ["parse","index","publish"]
try:
    topo({"x": ["y"], "y": ["x"]})
except ValueError:
    pass
else:
    raise AssertionError("cycle accepted")
print("PASS Q467")
