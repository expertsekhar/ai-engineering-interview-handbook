import math

def retry(call, attempts, base, cap, sleep):
    if attempts <= 0 or not (0 <= base <= cap):
        raise ValueError("invalid configuration")
    if not math.isfinite(cap):
        raise ValueError("finite cap required")
    delay = base
    for index in range(attempts):
        try:
            return call()
        except TimeoutError:
            if index == attempts-1:
                raise
            sleep(delay)
            delay = min(cap, delay * 2)

events = iter([TimeoutError(), TimeoutError(), "ok"])
def read():
    v = next(events)
    if isinstance(v, Exception):
        raise v
    return v

waited = []
assert retry(read, 3, .1, .15, waited.append) == "ok"
assert waited == [.1, .15]
print("PASS Q468")
