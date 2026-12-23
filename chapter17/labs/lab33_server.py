import json
import sys

VERSION = "2026-07-28"
PREFIX = "io.modelcontextprotocol/"
TOOL = {
    "name": "double",
    "description": "Double a small integer",
    "inputSchema": {
        "type": "object",
        "properties": {"n": {"type": "integer",
                             "minimum": -1000,
                             "maximum": 1000}},
        "required": ["n"], "additionalProperties": False
    }
}

def handle(req):
    envelope = {"jsonrpc": "2.0", "id": req["id"]}

    def error(code, message, data=None):
        body = {"code": code, "message": message}
        if data is not None:
            body["data"] = data
        return {**envelope, "error": body}

    def complete(**fields):
        return {**envelope, "result": {
            "resultType": "complete", **fields}}

    params = req.get("params", {})
    meta = params.get("_meta", {})
    requested = meta.get(PREFIX + "protocolVersion")
    if requested != VERSION:
        return error(-32022, "Unsupported protocol version",
                     {"supported": [VERSION],
                      "requested": requested})
    if not isinstance(meta.get(PREFIX + "clientCapabilities"), dict):
        return error(-32602, "Missing capabilities")

    method = req["method"]
    if method == "server/discover":
        return complete(supportedVersions=[VERSION],
                        capabilities={"tools": {}},
                        ttlMs=0, cacheScope="private")
    if method == "tools/list":
        return complete(tools=[TOOL],
                        ttlMs=0, cacheScope="private")
    if method == "tools/call":
        if params.get("name") != "double":
            return error(-32602, "Unknown tool")
        args = params.get("arguments", {})
        ok = (isinstance(args, dict)
              and set(args) == {"n"}
              and type(args["n"]) is int
              and -1000 <= args["n"] <= 1000)
        text = str(2 * args["n"]) if ok else "Invalid n"
        return complete(content=[{"type": "text",
                                  "text": text}],
                        isError=not ok)
    return error(-32601, "Method not found")

# Restricted fixture: valid JSON-RPC request envelopes only.
# No notifications, concurrency, auth or general validation.
for line in sys.stdin:
    response = handle(json.loads(line))
    print(json.dumps(response), flush=True)
