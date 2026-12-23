import sqlite3

db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys = ON")
db.executescript("""
CREATE TABLE requests(
    id INTEGER PRIMARY KEY, model TEXT NOT NULL,
    expected TEXT NOT NULL);
CREATE TABLE outcomes(
    request_id INTEGER PRIMARY KEY REFERENCES requests(id),
    predicted TEXT NOT NULL, latency_ms INTEGER NOT NULL
    CHECK(latency_ms >= 0));
""")
db.executemany("INSERT INTO requests VALUES (?, ?, ?)", [
    (1, "A", "billing"), (2, "A", "access"), (3, "A", "review"),
    (4, "B", "billing"), (5, "B", "delivery"), (6, "B", "review"),
])
db.executemany("INSERT INTO outcomes VALUES (?, ?, ?)", [
    (1, "billing", 120), (2, "billing", 200),
    (4, "billing", 100), (5, "delivery", 180), (6, "access", 210),
])
query = """
WITH counts AS (
  SELECT r.model, COUNT(*) AS total,
         COUNT(o.request_id) AS completed,
         SUM(CASE WHEN o.predicted=r.expected THEN 1 ELSE 0 END)
             AS correct
  FROM requests r LEFT JOIN outcomes o ON r.id=o.request_id
  WHERE r.model = ?
  GROUP BY r.model
)
SELECT model, total, completed, correct,
       ROUND(100.0*completed/total, 1) AS coverage_pct,
       ROUND(100.0*correct/NULLIF(completed,0), 1) AS accuracy_pct
FROM counts
"""
for model in ("A", "B"):
    print(db.execute(query, (model,)).fetchone())
assert db.execute(query, ("A",)).fetchone() == ("A",3,2,1,66.7,50.0)
assert db.execute(query, ("B",)).fetchone() == ("B",3,3,2,100.0,66.7)
db.close()
