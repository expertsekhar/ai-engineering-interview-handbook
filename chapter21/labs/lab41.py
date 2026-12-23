import json
import hashlib
import secrets

class Gate:
    def __init__(self):
        self.approvals = {}
        self.tickets = []
        self.audit = []

    def valid(self, actor, call):
        return (type(call) is dict
                and set(call) == {"tool", "tenant", "title"}
                and call["tool"] == "create_ticket"
                and call["tenant"] == actor[0]
                and type(call["title"]) is str
                and 0 < len(call["title"].strip()) <= 80)

    def fingerprint(self, actor, call):
        raw = json.dumps([actor, call], sort_keys=True,
                         separators=(",", ":")).encode()
        return hashlib.sha256(raw).hexdigest()

    def approve(self, actor, call, now):
        # Trusted approval UI, never exposed as model tool.
        if not self.valid(actor, call):
            raise ValueError("invalid request")
        token = secrets.token_urlsafe(32)
        self.approvals[token] = (
            self.fingerprint(actor, call), now + 60)
        return token

    def execute(self, actor, call, token, now):
        if not self.valid(actor, call):
            return self.record("DENY_SCHEMA_SCOPE")
        entry = (self.approvals.get(token)
                 if type(token) is str else None)
        if entry is None:
            return self.record("DENY_NO_APPROVAL")
        fp, expiry = entry
        if now >= expiry:
            del self.approvals[token]
            return self.record("DENY_EXPIRED")
        if fp != self.fingerprint(actor, call):
            return self.record("DENY_MISMATCH")
        del self.approvals[token]
        self.tickets.append((actor[0], call["title"]))
        return self.record("CREATED")

    def record(self, event):
        self.audit.append(event)
        return event

g = Gate()
actor = ("A", "alice")
call = {"tool": "create_ticket", "tenant": "A",
        "title": "Synthetic test ticket"}
token = g.approve(actor, call, 100)
other = ("A", "alex")
wrong_scope = dict(call, tenant="B")
changed = dict(call, title="Changed title")

assert (g.execute(actor, wrong_scope, token, 101)
        == "DENY_SCHEMA_SCOPE")
assert (g.execute(other, call, token, 101)
        == "DENY_MISMATCH")
assert (g.execute(actor, changed, token, 101)
        == "DENY_MISMATCH")
assert (g.execute(actor, call, token, 101)
        == "CREATED")
assert (g.execute(actor, call, token, 102)
        == "DENY_NO_APPROVAL")

expired = g.approve(actor, call, 100)
assert (g.execute(actor, call, expired, 160)
        == "DENY_EXPIRED")
assert g.tickets == [("A", "Synthetic test ticket")]
assert all(call["title"] not in event for event in g.audit)
print("Audit:", ", ".join(g.audit))
print("Tickets created:", len(g.tickets))
print("PASS: scope, binding, expiry and replay")
