from dataclasses import dataclass
import json

ORDERS = {
    "O1": ("A", "shipped"),
    "O2": ("B", "processing"),
}

@dataclass(frozen=True)
class Context:
    tenant: str

def dispatch(ctx, call):
    if call.get("tool") != "order_status":
        return {"error": "unknown_tool"}
    args = call.get("args")
    if (not isinstance(args, dict)
            or set(args) != {"order_id"}
            or type(args["order_id"]) is not str):
        return {"error": "invalid_arguments"}
    oid = args["order_id"]
    order = ORDERS.get(oid)
    if not order or order[0] != ctx.tenant:
        return {"error": "unavailable"}
    return {"order_id": oid, "status": order[1]}

def run(ctx, decide, max_turns=4):
    trace, seen, evidence = [], set(), {}
    for _ in range(max_turns):
        action = decide(tuple(trace))
        if not isinstance(action, dict):
            return "invalid_action", trace
        if action.get("type") == "finish":
            oid = action.get("order_id")
            if type(oid) is not str or oid not in evidence:
                return "unverified", trace
            return evidence[oid]["status"], trace
        if action.get("type") != "call":
            return "invalid_action", trace
        key = json.dumps(action, sort_keys=True)
        if key in seen:
            return "repeat_blocked", trace
        seen.add(key)
        result = dispatch(ctx, action)
        trace.append(result)
        if "error" in result:
            return result["error"], trace
        evidence[result["order_id"]] = result
    return "budget_exhausted", trace

def call(oid):
    return {"type": "call", "tool": "order_status",
            "args": {"order_id": oid}}

def lookup_then_finish(oid):
    def decide(trace):
        if not trace:
            return call(oid)
        return {"type": "finish", "order_id": oid}
    return decide

ctx = Context("A")
cases = [
    ("normal", lookup_then_finish("O1"), 4, "shipped"),
    ("cross tenant", lookup_then_finish("O2"), 4,
     "unavailable"),
    ("unknown tool", lambda _: {"type": "call",
     "tool": "delete_order"}, 4, "unknown_tool"),
    ("bad schema", lambda _: call(7), 4,
     "invalid_arguments"),
    ("repeat", lambda _: call("O1"), 4,
     "repeat_blocked"),
    ("budget", lookup_then_finish("O1"), 1,
     "budget_exhausted"),
    ("fabricated", lambda _: {"type": "finish",
     "order_id": "O1"}, 4, "unverified"),
]
for name, decide, budget, expected in cases:
    result, trace = run(ctx, decide, budget)
    assert result == expected, (name, result)
    print(f"{name}: {result} ({len(trace)} calls)")
print("7/7 tests PASS")
