# In-memory teaching model, not an authentication service.
from dataclasses import dataclass
from hashlib import sha256

@dataclass(frozen=True)
class Session:
    tenant: str
    subject: str
    role: str

# In production, verified identity provides Session.
docs = {
    ("A", "policy"): ("staff", "Leave policy: 20 days."),
    ("A", "bonus"): ("hr", "Bonus policy: confidential."),
    ("B", "policy"): ("staff", "Leave policy: 15 days."),
}
revisions = {"A": 1, "B": 1}
cache = {}
PROMPT_REV = "p1"
MODEL_REV = "deterministic-v1"

def visible(session, doc_id):
    row = docs.get((session.tenant, doc_id))
    return row is not None and row[0] in ("staff", session.role)

def publish(tenant, doc_id, role, body):
    # Single-threaded atomicity assumption for this lab.
    docs[(tenant, doc_id)] = (role, body)
    revisions[tenant] += 1

def key_for(session, question):
    qhash = sha256(question.encode("utf-8")).hexdigest()
    return (session.tenant, session.subject, session.role,
            revisions[session.tenant], PROMPT_REV,
            MODEL_REV, qhash)

def answer(session, question):
    if session.tenant not in revisions:
        raise ValueError("unknown tenant")
    key = key_for(session, question)
    hit = cache.get(key)
    if hit is not None and visible(session, hit[0]):
        return hit[1], "hit"
    terms = set(question.lower().split())
    if not terms:
        return "Insufficient authorized evidence.", "abstain"
    for tenant, doc_id in sorted(docs):
        if tenant != session.tenant or not visible(session, doc_id):
            continue
        _, body = docs[(tenant, doc_id)]
        if terms <= set(body.lower().replace(":", "").split()):
            value = f"{body} [source: {doc_id}]"
            cache[key] = (doc_id, value)
            return value, "miss"
    return "Insufficient authorized evidence.", "abstain"

a = Session("A", "alex", "staff")
b = Session("B", "alex", "staff")
hr = Session("A", "alex", "hr")
print("A:", answer(a, "leave policy"))
print("A again:", answer(a, "leave policy"))
print("B:", answer(b, "leave policy"))
assert answer(a, "leave policy") == (
    "Leave policy: 20 days. [source: policy]", "hit")
assert answer(b, "leave policy")[0].startswith("Leave policy: 15")
assert answer(hr, "bonus policy")[1] == "miss"
assert answer(a, "bonus policy")[1] == "abstain"
publish("A", "policy", "staff", "Leave policy: 22 days.")
print("A revised:", answer(a, "leave policy"))
assert answer(a, "leave policy")[0].startswith("Leave policy: 22")
publish("A", "bonus", "executive", "Bonus policy: confidential.")
print("HR after restriction:", answer(hr, "bonus policy"))
assert answer(hr, "bonus policy")[1] == "abstain"
assert answer(a, "travel policy")[1] == "abstain"
assert answer(a, " ")[1] == "abstain"
print("PASS: tenant, role, revision and evidence tests")
