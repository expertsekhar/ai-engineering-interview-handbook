import hashlib
import json
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

def digest(tenant, ticket, note):
    data = json.dumps([tenant, ticket, note],
                      separators=(",", ":"))
    return hashlib.sha256(data.encode()).hexdigest()

def setup(db):
    db.executescript("""
    CREATE TABLE requests(
      id TEXT PRIMARY KEY, tenant TEXT NOT NULL,
      ticket TEXT NOT NULL, note TEXT NOT NULL,
      fingerprint TEXT NOT NULL, state TEXT NOT NULL,
      reviewer TEXT
    );
    CREATE TABLE effects(
      request_id TEXT PRIMARY KEY,
      tenant TEXT NOT NULL, ticket TEXT NOT NULL,
      note TEXT NOT NULL
    );
    """)

def propose(db, rid, tenant, ticket, note):
    fp = digest(tenant, ticket, note)
    with db:
        db.execute("INSERT INTO requests VALUES"
                   "(?,?,?,?,?,'pending',NULL)",
                   (rid, tenant, ticket, note, fp))
    return fp

def approve(db, rid, fp, identity):
    # Identity is supplied by a trusted test harness.
    if identity != ("manager-A", "A"):
        return False
    with db:
        cur = db.execute(
            "UPDATE requests SET state='approved',"
            "reviewer=? WHERE id=? AND tenant=? "
            "AND fingerprint=? AND state='pending'",
            (identity[0], rid, identity[1], fp))
        return cur.rowcount == 1

def apply(db, rid, tenant):
    with db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute(
            "SELECT tenant,ticket,note,fingerprint,"
            "state FROM requests WHERE id=? "
            "AND tenant=?", (rid, tenant)).fetchone()
        if row is None:
            return "unavailable"
        scope, ticket, note, fp, state = row
        if digest(scope, ticket, note) != fp:
            return "changed"
        if state == "done":
            return "already_done"
        if state != "approved":
            return "approval_required"
        db.execute("INSERT INTO effects VALUES(?,?,?,?)",
                   (rid, scope, ticket, note))
        db.execute("UPDATE requests SET state='done' "
                   "WHERE id=?", (rid,))
        return "applied"

with TemporaryDirectory() as tmp:
    path = Path(tmp) / "workflow.db"
    db = sqlite3.connect(path, isolation_level="IMMEDIATE")
    setup(db)
    fp = propose(db, "R1", "A", "T1", "Checked policy")
    assert apply(db, "R1", "A") == "approval_required"
    assert not approve(db, "R1", fp, ("viewer", "A"))
    assert not approve(db, "R1", "wrong", ("manager-A", "A"))
    assert apply(db, "R1", "B") == "unavailable"
    assert approve(db, "R1", fp, ("manager-A", "A"))
    print("approval gates: PASS")
    db.close()
    db = sqlite3.connect(path, isolation_level="IMMEDIATE")
    resumed = apply(db, "R1", "A")
    replayed = apply(db, "R1", "A")
    assert (resumed, replayed) == ("applied", "already_done")
    print("resume:", resumed)
    print("replay:", replayed)
    assert db.execute("SELECT count(*) FROM effects"
                      ).fetchone()[0] == 1
    fp = propose(db, "R2", "A", "T2", "Original")
    assert approve(db, "R2", fp, ("manager-A", "A"))
    with db:
        db.execute("UPDATE requests SET note='Changed' "
                   "WHERE id='R2'")
    assert apply(db, "R2", "A") == "changed"
    assert db.execute("SELECT count(*) FROM effects"
                      ).fetchone()[0] == 1
    print("single effect and changed payload: PASS")
    db.close()
