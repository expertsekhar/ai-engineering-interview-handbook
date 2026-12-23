from collections import deque
import math

class SlidingLimit:
    def __init__(self, count, seconds):
        if (type(count) is not int or count <= 0
                or seconds <= 0 or not math.isfinite(seconds)):
            raise ValueError("invalid limit")
        self.count = count
        self.seconds = seconds
        self.times = deque()
        self.last = -math.inf

    def allow(self, now):
        if not math.isfinite(now) or now < self.last:
            raise ValueError("non-monotonic time")
        self.last = now
        while self.times and self.times[0] <= now-self.seconds:
            self.times.popleft()
        if len(self.times) >= self.count:
            return False
        self.times.append(now)
        return True

r = SlidingLimit(2, 10)
assert [r.allow(t) for t in [0, 1, 2, 10]] == [True,True,False,True]
print("PASS Q466")
