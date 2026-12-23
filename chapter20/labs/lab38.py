import hashlib
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

def digest(data):
    return hashlib.sha256(data).hexdigest()

def package(root):
    files = {"prompt.txt": b"Respond using approved facts.",
             "policy.json": b'{"read_only":true}'}
    for name, data in files.items():
        (root / name).write_bytes(data)
    manifest = {name: digest(data)
                for name, data in files.items()}
    raw = json.dumps(manifest, sort_keys=True).encode()
    (root / "manifest.json").write_bytes(raw)
    return digest(raw)

def verify(root, expected):
    raw = (root / "manifest.json").read_bytes()
    if digest(raw) != expected:
        return False
    manifest = json.loads(raw)
    return all(digest((root / name).read_bytes()) == sha
               for name, sha in manifest.items())

def assess(rows):
    times = sorted(r["ms"] for r in rows)
    n = len(rows)
    assert n > 0
    return {"n": n, "p95": times[math.ceil(.95*n)-1],
            "errors": sum(r["error"] for r in rows)/n,
            "critical": sum(r["critical"] for r in rows)}

def promote(stats):
    return (stats["n"] >= 100 and stats["p95"] <= 1000
            and stats["errors"] <= .01
            and stats["critical"] == 0)

def sample(n, ms, errors=0, critical=0):
    return [{"ms": ms + (i % 10)*10,
             "error": i < errors,
             "critical": i < critical} for i in range(n)]

with TemporaryDirectory() as tmp:
    root = Path(tmp)
    expected = package(root)
    assert verify(root, expected)
    (root / "prompt.txt").write_text("changed")
    assert not verify(root, expected)
    print("Integrity: PASS; tampering detected")

    baseline = assess(sample(100, 640))
    candidate = assess(sample(100, 800, 2))
    print("Baseline:", baseline)
    print("Candidate:", candidate)
    active = "candidate" if promote(candidate) else "stable"
    print("Active release:", active)
    assert active == "stable"
    assert promote(assess(sample(100, 800, 1)))
    assert not promote(assess(sample(100, 800, 0, 1)))
    assert not promote(assess(sample(20, 800)))
