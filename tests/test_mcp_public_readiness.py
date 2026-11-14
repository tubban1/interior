"""Live MCP handshake must not depend on the design database being healthy."""
from __future__ import annotations
import subprocess
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))

import main
import request_limit

HEADERS={
    "Accept":"application/json,text/event-stream",
    "Mcp-Protocol-Version":"2025-11-25",
}


class PublicHandshakeTests(unittest.TestCase):
    def test_public_protocol_and_capabilities_survive_storage_outage(self):
        # FastMCP session_manager is intentionally single-use per process.
        # A child process models an actual fresh serverless instance and
        # prevents the whole suite from re-entering a closed manager.
        proc=subprocess.run([sys.executable,str(Path(__file__)),"--verify-handshake"],
                            cwd=ROOT,text=True,capture_output=True,timeout=15)
        self.assertEqual(proc.returncode,0,proc.stdout+"\n"+proc.stderr)

    def test_bounded_burst_limiter(self):
        with patch.dict(request_limit._WINDOWS,{},clear=True):
            self.assertTrue(request_limit.allow("test-ip","post",2))
            self.assertTrue(request_limit.allow("test-ip","post",2))
            self.assertFalse(request_limit.allow("test-ip","post",2))
            self.assertTrue(request_limit.allow("other-ip","post",2))
            self.assertTrue(request_limit.allow("test-ip","get",2))
            self.assertFalse(request_limit.allow("test-ip","post",-1))



def verify_handshake_child():
    with patch.object(main.store,"db_connection",
                          side_effect=AssertionError("Database must not be called during MCP handshake")):
            with patch.dict(request_limit._WINDOWS,{},clear=True):
                with TestClient(main.app,base_url="http://localhost:8000") as client:
                    for method,params in (
                        ("initialize",{
                            "protocolVersion":"2025-11-25",
                            "capabilities":{},
                            "clientInfo":{"name":"interior-test","version":"1.0"},
                        }),
                        ("tools/list",{}),
                        ("resources/list",{}),
                        ("resources/read",{"uri":"ui://interior/scene-card-v1.html"}),
                    ):
                        resp=client.post("/mcp",headers=HEADERS,json={
                            "jsonrpc":"2.0","id":11,"method":method,"params":params})
                        assert resp.status_code==200,(method,resp.text)
                        assert "result" in resp.json(),method
                        if method=="resources/read":
                            content=resp.json()["result"]["contents"][0]
                            assert content["mimeType"]=="text/html;profile=mcp-app"
                            assert len(content["text"])>3000
                    # The *installed* ChatGPT app still registers /anonymous/mcp;
                    # do not assume the user migrated it to the canonical /mcp.
                    legacy=client.post("/anonymous/mcp",headers=HEADERS,json={
                        "jsonrpc":"2.0","id":20,"method":"tools/list","params":{}})
                    assert legacy.status_code==200,legacy.text
                    assert len(legacy.json()["result"]["tools"])==9
                    stale_legacy=client.post("/anonymous/mcp",headers={**HEADERS,
                        "Authorization":"Bearer stale"},json={
                        "jsonrpc":"2.0","id":18,"method":"tools/list","params":{}})
                    assert stale_legacy.status_code==401,stale_legacy.text
                    stale=client.post("/mcp",headers={**HEADERS,
                        "Authorization":"Bearer stale"},json={
                        "jsonrpc":"2.0","id":19,"method":"tools/list","params":{}})
                    assert stale.status_code==401,stale.text
                    result=client.post("/mcp",headers=HEADERS,json={
                        "jsonrpc":"2.0","id":21,"method":"tools/call",
                        "params":{"name":"get_capabilities","arguments":{}}})
                    assert result.status_code==200,result.text
                    reply=result.json()["result"]
                    payload=reply.get("structuredContent") or json.loads(reply["content"][0]["text"])
                    assert payload["ok"]
                    # Anonymous concept planning does not persist an unmeasured room.
                    concept=client.post("/mcp",headers=HEADERS,json={
                        "jsonrpc":"2.0","id":22,"method":"tools/call",
                        "params":{"name":"create_design",
                                  "arguments":{"request":"Design a tea room"}}})
                    assert concept.status_code==200
                    reply=concept.json()["result"]
                    payload=reply.get("structuredContent") or json.loads(reply["content"][0]["text"])
                    assert payload["status"]=="concept"
                    assert payload["saved"] is False


if __name__ == "__main__":
    if "--verify-handshake" in sys.argv:
        verify_handshake_child()
        print("PUBLIC_MCP_HANDSHAKE_PASS")
    else:
        unittest.main()
