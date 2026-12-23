from dataclasses import dataclass

@dataclass(frozen=True)
class Session:
    tenant: str
    user: str

DOCS = {
    "a1": ("A", "leave policy", {"alice", "alex"}),
    "a2": ("A", "payroll policy", {"alex"}),
    "b1": ("B", "leave policy", {"bob"}),
}

class Search:
    def __init__(self):
        self.docs = dict(DOCS)
        self.epoch = 0
        self.cache = {}

    def allowed(self, s, doc_id):
        doc = self.docs.get(doc_id)
        return (doc is not None and doc[0] == s.tenant
                and s.user in doc[2])

    def search(self, s, query):
        # Session is supplied by trusted authentication.
        key = (s.tenant, s.user, self.epoch, query)
        if key not in self.cache:
            matches = [
                d for d, (_, text, _) in self.docs.items()
                if self.allowed(s, d)
                and query.casefold() in text.casefold()
            ]
            self.cache[key] = tuple(sorted(matches))
        # Reauthorize before exposing any cached result.
        return [d for d in self.cache[key]
                if self.allowed(s, d)]

    def revoke(self, doc_id, user):
        tenant, text, readers = self.docs[doc_id]
        self.docs[doc_id] = (tenant, text, readers-{user})
        self.epoch += 1
        self.cache.clear()

svc = Search()
alice = Session("A", "alice")
alex = Session("A", "alex")
bob = Session("B", "bob")

print("Alice:", svc.search(alice, "policy"))
print("Alex:", svc.search(alex, "policy"))
print("Bob:", svc.search(bob, "policy"))
assert svc.search(alice, "policy") == ["a1"]
assert svc.search(alex, "policy") == ["a1", "a2"]
assert svc.search(bob, "policy") == ["b1"]
assert not svc.allowed(alice, "b1")
assert not svc.allowed(alice, "a2")
assert svc.search(alice, "payroll") == []

svc.revoke("a1", "alice")
print("Alice after revoke:", svc.search(alice, "policy"))
assert svc.search(alice, "policy") == []
assert svc.search(alex, "policy") == ["a1", "a2"]
assert svc.search(bob, "policy") == ["b1"]
print("PASS: isolation and revocation")
