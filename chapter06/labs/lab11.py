import pandas as pd

events = pd.DataFrame([
    ("A", "2026-01-01", "2026-01-01", 10),
    ("A", "2026-01-04", "2026-01-04", 20),
    ("A", "2026-01-07", "2026-01-10", 30),
    ("A", "2026-01-08", "2026-01-08", 40),
    ("B", "2026-01-04", "2026-01-04", 5),
], columns=["account", "event_at", "available_at", "amount"])
snapshots = pd.DataFrame([
    (1, "A", "2026-01-08"),
    (2, "A", "2026-01-11"),
    (3, "B", "2026-01-08"),
    (4, "C", "2026-01-08"),
], columns=["row_id", "account", "cutoff"])

for col in ["event_at", "available_at"]:
    events[col] = pd.to_datetime(events[col], utc=True)
snapshots["cutoff"] = pd.to_datetime(
    snapshots["cutoff"], utc=True
)

def build_features(snap, evt):
    assert snap["row_id"].is_unique
    rows = snap.merge(evt, on="account", how="left")
    eligible = rows[
        (rows.event_at >= rows.cutoff - pd.Timedelta(days=7))
        & (rows.event_at < rows.cutoff)
        & (rows.available_at <= rows.cutoff)
    ]
    agg = eligible.groupby("row_id").agg(
        event_count=("event_at", "size"),
        amount_sum=("amount", "sum")
    )
    result = snap[["row_id"]].join(agg, on="row_id")
    cols = ["event_count", "amount_sum"]
    result[cols] = result[cols].fillna(0)
    return result.astype({"event_count": int, "amount_sum": int})

features = build_features(snapshots, events)
assert features.event_count.tolist() == [2, 3, 1, 0]
assert features.amount_sum.tolist() == [30, 90, 5, 0]
print(features.to_string(index=False))

extra = pd.DataFrame([
    ("A", "2026-01-15", "2026-01-15", 999),
    ("A", "2026-01-06", "2026-01-20", 999)
], columns=events.columns)
for col in ["event_at", "available_at"]:
    extra[col] = pd.to_datetime(extra[col], utc=True)
expanded = pd.concat([events, extra], ignore_index=True)
pd.testing.assert_frame_equal(
    features, build_features(snapshots, expanded)
)
print("Future and late-arrival invariance: PASS")
