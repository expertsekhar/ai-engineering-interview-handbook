import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE events(
    event_id TEXT PRIMARY KEY,
    entity TEXT NOT NULL,
    units INTEGER NOT NULL
);
CREATE TABLE totals(
    entity TEXT PRIMARY KEY,
    units INTEGER NOT NULL
);
CREATE TABLE checkpoint(next_offset INTEGER NOT NULL);
INSERT INTO checkpoint VALUES (0);
""")

def next_offset():
    return db.execute("SELECT next_offset FROM checkpoint").fetchone()[0]

def consume(record, crash=False):
    offset, eid, entity, units = record
    with db:  # atomic commit or rollback
        cursor = next_offset()
        if offset < cursor:
            return "already checkpointed"
        if offset != cursor:
            raise ValueError("offset gap")
        previous = db.execute(
            "SELECT entity, units FROM events WHERE event_id=?",
            (eid,)).fetchone()
        if previous is None:
            db.execute("INSERT INTO events VALUES (?,?,?)",
                       (eid, entity, units))
            db.execute("""
                INSERT INTO totals VALUES (?,?)
                ON CONFLICT(entity) DO UPDATE
                SET units=totals.units+excluded.units
            """, (entity, units))
        elif previous != (entity, units):
            raise ValueError("event ID payload conflict")
        db.execute("UPDATE checkpoint SET next_offset=?",
                   (offset+1,))
        if crash:
            raise RuntimeError("simulated pre-commit failure")
    return "committed"

def state():
    return (next_offset(), db.execute(
        "SELECT entity,units FROM totals ORDER BY entity").fetchall())

stream = [(0,"e1","A",2), (1,"e2","A",3),
          (2,"e1","A",2), (3,"e3","B",7)]
assert consume(stream[0]) == "committed"
try:
    consume(stream[1], crash=True)
except RuntimeError:
    pass
assert state() == (1, [("A",2)])
print("After failed transaction:", state())

for record in stream:
    consume(record)
assert state() == (4, [("A",5),("B",7)])
print("After replay:", state())
try:
    consume((4,"e1","A",99))
except ValueError:
    pass
else:
    raise AssertionError("conflicting event accepted")
assert state() == (4, [("A",5),("B",7)])
assert db.execute("SELECT COUNT(*) FROM events").fetchone()[0] == 3
print("PASS: three unique events, replay and conflict checks")
