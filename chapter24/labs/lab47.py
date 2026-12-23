import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE features(
    fid INTEGER PRIMARY KEY,
    entity TEXT NOT NULL,
    event_time INTEGER NOT NULL,
    available_time INTEGER NOT NULL,
    score INTEGER NOT NULL
);
CREATE TABLE predictions(
    pid INTEGER PRIMARY KEY,
    entity TEXT NOT NULL,
    prediction_time INTEGER NOT NULL
);
""")

db.executemany("INSERT INTO features VALUES (?,?,?,?,?)", [
    (1,"A",5,6,10),
    (2,"A",12,20,99),  # arrived after prediction 12
    (3,"A",10,11,15),
    (4,"A",10,13,17),  # later correction of event 10
    (5,"B",1,2,8)
])
db.executemany("INSERT INTO predictions VALUES (?,?,?)", [
    (1,"A",12), (2,"A",15), (3,"A",22),
    (4,"B",40), (5,"C",20)
])

sql = """
WITH eligible AS (
    SELECT p.pid, f.fid, f.score,
           ROW_NUMBER() OVER (
               PARTITION BY p.pid
               ORDER BY f.event_time DESC,
                        f.available_time DESC, f.fid DESC
           ) AS rn
    FROM predictions p
    JOIN features f ON f.entity=p.entity
      AND f.event_time <= p.prediction_time
      AND f.available_time <= p.prediction_time
      AND f.event_time >= p.prediction_time - ?
)
SELECT p.pid, p.entity, p.prediction_time, e.score
FROM predictions p
LEFT JOIN eligible e ON e.pid=p.pid AND e.rn=1
ORDER BY p.pid
"""

rows = db.execute(sql, (30,)).fetchall()
expected = [(1,"A",12,15), (2,"A",15,17),
            (3,"A",22,99), (4,"B",40,None),
            (5,"C",20,None)]
assert rows == expected
for row in rows:
    print(row)

# Shorter TTL makes the feature at time 10 stale at t=15.
tight = db.execute(sql, (4,)).fetchall()
assert tight[1][-1] is None
assert tight[0][-1] == 15
print("PASS: availability, corrections and TTL")
