def retry_plan(max_retries, base_ms, cap_ms, budget_ms):
    if max_retries < 0 or min(base_ms, cap_ms) <= 0 or budget_ms < 0:
        raise ValueError("invalid retry settings")
    delay = min(base_ms, cap_ms)
    plan, remaining = [], budget_ms
    for _ in range(max_retries):
        if delay > remaining:
            break
        plan.append(delay)
        remaining -= delay
        delay = min(cap_ms, 2 * delay)
    return plan

assert retry_plan(5, 100, 400, 800) == [100, 200, 400]
assert retry_plan(3, 100, 400, 0) == []
assert retry_plan(3, 100, 50, 200) == [50, 50, 50]
