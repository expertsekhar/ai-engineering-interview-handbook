import json
def reject_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result
def parse_reply(raw):
    obj = json.loads(raw, object_pairs_hook=reject_duplicates)
    if not isinstance(obj, dict) or set(obj) != {"label", "score"}:
        raise ValueError("wrong fields")
    if obj["label"] not in ("accept", "review"):
        raise ValueError("invalid label")
    score = obj["score"]
    if type(score) not in (int, float) or not 0 <= score <= 1:
        raise ValueError("invalid score")
    return obj
assert parse_reply('{"label":"review","score":0.4}')["score"] == .4
for raw in ['{"label":"accept","score":true}',
            '{"label":"accept","score":NaN}',
            '{"label":"accept","score":0,"score":1}']:
    try:
        parse_reply(raw)
    except ValueError:
        continue
    raise AssertionError("invalid reply accepted")
