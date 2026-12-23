import json
import subprocess
import sys
from pathlib import Path

SERVER = Path(__file__).with_name("lab33_server.py")
VERSION = "2026-07-28"
P = "io.modelcontextprotocol/"

def rpc(method, args=None, version=VERSION):
    msg = {"jsonrpc": "2.0", "id": 1, "method": method,
           "params": {**(args or {}), "_meta": {
               P + "protocolVersion": version,
               P + "clientInfo": {"name": "demo-client",
                                    "version": "1.0"},
               P + "clientCapabilities": {}}}}
    # Deliberately launch a fresh process for every request.
    run = subprocess.run([sys.executable, str(SERVER)],
                         input=json.dumps(msg) + "\n",
                         text=True, capture_output=True,
                         check=True, timeout=5)
    response = json.loads(run.stdout)
    assert response["id"] == msg["id"]
    return response

r = rpc("tools/call", {"name": "double",
                     "arguments": {"n": 7}})["result"]
assert not r["isError"] and r["content"][0]["text"] == "14"
print("Direct call in fresh process: 14")
r = rpc("server/discover")["result"]
assert VERSION in r["supportedVersions"]
print("Discovery:", VERSION)
r = rpc("tools/list")["result"]
assert r["tools"][0]["name"] == "double"
print("Tools: double")
r = rpc("tools/call", {"name": "double",
                     "arguments": {"n": True}})["result"]
assert r["isError"]
print("Invalid arguments: rejected")
r = rpc("tools/list", version="1900-01-01")
assert r["error"]["code"] == -32022
print("Unsupported version: rejected")
r = rpc("unknown")
assert r["error"]["code"] == -32601
print("Unknown method: rejected")
