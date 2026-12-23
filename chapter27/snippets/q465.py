from collections import OrderedDict

class LRU:
    def __init__(self, capacity):
        if capacity <= 0:
            raise ValueError("invalid capacity")
        self.capacity = capacity
        self.data = OrderedDict()

    def get(self, key):
        if key not in self.data:
            return False, None
        self.data.move_to_end(key)
        return True, self.data[key]

    def put(self, key, value):
        self.data[key] = value
        self.data.move_to_end(key)
        if len(self.data) > self.capacity:
            self.data.popitem(last=False)

c = LRU(2)
c.put("a", None)
c.put("b", 2)
assert c.get("a") == (True, None)
c.put("c", 3)
assert c.get("b") == (False, None)
assert c.get("a") == (True, None)
print("PASS Q465")
