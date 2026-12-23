import sqlite3, struct, math
from pathlib import Path
from tempfile import TemporaryDirectory

DIM = 3
def pack(values):
    v = [float(x) for x in values]
    if len(v) != DIM or not all(map(math.isfinite, v)):
        raise ValueError("Invalid vector")
    n = math.hypot(*v)
    if not n or not math.isfinite(n):
        raise ValueError("Invalid norm")
    return struct.pack("<3f", *(x/n for x in v))

def dot(a, b):
    if a is None or b is None:
        return None
    return sum(x*y for x,y in zip(
        struct.unpack("<3f", a), struct.unpack("<3f", b)))

def connect(path):
    db = sqlite3.connect(path)
    db.create_function("dot", 2, dot, deterministic=True)
    return db

DDL = """
CREATE TABLE vectors(
 tenant TEXT NOT NULL, model TEXT NOT NULL,
 id TEXT NOT NULL, rev INTEGER NOT NULL,
 active INTEGER NOT NULL CHECK(active IN (0,1)),
 embedding BLOB,
 PRIMARY KEY(tenant,model,id),
 CHECK((active=1 AND embedding IS NOT NULL
        AND length(embedding)=12)
       OR (active=0 AND embedding IS NULL))
);
CREATE INDEX scope ON vectors(tenant,model,active);
"""

def put(db, tenant, model, id_, rev, vector):
    # A None vector is a versioned deletion tombstone.
    data = pack(vector) if vector is not None else None
    db.execute("""
      INSERT INTO vectors VALUES(?,?,?,?,?,?)
      ON CONFLICT(tenant,model,id) DO UPDATE
      SET rev=excluded.rev, active=excluded.active,
          embedding=excluded.embedding
      WHERE excluded.rev > vectors.rev
    """, (tenant,model,id_,rev,int(data is not None),data))

def search(db, tenant, model, q, k=3):
    return db.execute("""
      SELECT id,rev,dot(embedding,?) AS score
      FROM vectors WHERE tenant=? AND model=? AND active=1
      ORDER BY score DESC,id ASC LIMIT ?
    """, (pack(q),tenant,model,k)).fetchall()

with TemporaryDirectory() as tmp:
    path = Path(tmp)/"vectors.db"
    db = connect(path)
    db.executescript(DDL)
    with db:
        put(db,"A","m1","P1",2,[1,0,0])
        put(db,"A","m1","P2",1,[.8,.6,0])
        put(db,"B","m1","P1",1,[1,0,0])
        put(db,"A","m2","P3",1,[1,0,0])
        put(db,"A","m1","P1",1,[0,1,0])  # stale
    q = [1,0,0]
    rows = search(db,"A","m1",q)
    assert [(r[0],r[1]) for r in rows] == [("P1",2),("P2",1)]
    print("Scoped top-k:",
          [(i,r,round(s,3)) for i,r,s in rows])
    with db:
        put(db,"A","m1","P1",3,None)
        put(db,"A","m1","P1",2,[1,0,0])  # stale add
    try:
        with db:
            put(db,"A","m1","P2",2,[0,1,0])
            put(db,"A","m1","bad",1,[0,0,0])
    except ValueError:
        pass  # previous write in the batch rolled back
    else:
        raise AssertionError("Invalid vector accepted")
    db.close()
    db = connect(path)
    rows = search(db,"A","m1",q)
    assert [(r[0],r[1]) for r in rows] == [("P2",1)]
    assert search(db,"B","m1",q)[0][:2] == ("P1",1)
    assert search(db,"A","m2",q)[0][:2] == ("P3",1)
    assert search(db,"C","m1",q) == []
    db.close()
    print("Reopened:", [(i,r,round(s,3)) for i,r,s in rows])
    print("Revision, tombstone, isolation, rollback: PASS")
