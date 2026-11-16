"""A stateless MCP must not hold a GET event stream open on Vercel.

Regression for the 300-second /mcp function timeout observed during a portal scan.
Run this test on its own: main.mcp's SDK session manager is single-use.
"""
from __future__ import annotations

import pathlib
import sys
import unittest

from fastapi.testclient import TestClient

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "cloud"))
import main


class StatelessGetTest(unittest.TestCase):
    def test_idle_get_returns_405_but_post_still_initializes(self):
        with TestClient(main.app, base_url="http://localhost:8000") as client:
            for route in ("/mcp", "/anonymous/mcp"):
                for protocol in ("2025-11-25", "2026-07-28"):
                    with self.subTest(route=route, protocol=protocol):
                        response=client.get(route,headers={
                            "Accept":"text/event-stream",
                            "Mcp-Protocol-Version":protocol,
                        })
                        self.assertEqual(response.status_code,405)
                        self.assertIn("POST",response.headers["allow"])
                        self.assertNotIn("text/event-stream",response.headers.get("content-type",""))
                        self.assertEqual(response.headers["cache-control"],"no-store")
            resp=client.post("/mcp",headers={
                "Accept":"application/json, text/event-stream",
                "Mcp-Protocol-Version":"2025-11-25",
            },json={"jsonrpc":"2.0","id":1,"method":"initialize","params":{
                "protocolVersion":"2025-11-25","capabilities":{},
                "clientInfo":{"name":"no-idle-get-regression","version":"1"}}})
            self.assertEqual(resp.status_code,200,resp.text)
            self.assertEqual(resp.json()["result"]["protocolVersion"],"2025-11-25")


if __name__=="__main__":
    unittest.main()
