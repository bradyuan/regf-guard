"""MCP server smoke test: initialize, list tools, one block and one pass per call path."""
import json, subprocess, sys, os

def rpc(lines):
    p = subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "mcp_server.py")],
                       input="\n".join(json.dumps(l) for l in lines) + "\n", capture_output=True, text=True, timeout=60)
    return {d["id"]: d for d in map(json.loads, p.stdout.splitlines())}

def test_mcp():
    out = rpc([{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
               {"jsonrpc": "2.0", "method": "notifications/initialized"},
               {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
               {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "check_reply", "arguments": {
                   "pack": "finra_guard", "reply": "This fund is guaranteed to return 12% with no risk."}}},
               {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "list_packs", "arguments": {}}},
               {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "check_reply", "arguments": {
                   "pack": "nope", "reply": "x"}}}])
    assert out[1]["result"]["serverInfo"]["name"] == "regf-guard"
    assert {t["name"] for t in out[2]["result"]["tools"]} == {"list_packs", "check_reply"}
    r = json.loads(out[3]["result"]["content"][0]["text"])
    assert r["send"] is False and r["reasons"]
    assert len(json.loads(out[4]["result"]["content"][0]["text"])) == 12
    assert out[5]["result"]["isError"] is True
    print("MCP OK")

if __name__ == "__main__":
    test_mcp()
