"""Ensure the unified registry's trusted quota context is independent of V2."""
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from fastapi.responses import JSONResponse

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'cloud'))
import main
import unified_mcp
from wholehome import source_guard


class UnifiedSourceTransport(unittest.TestCase):
    def test_unified_without_v2_sets_and_resets_attested_context(self):
        async def inspect(request, server):
            return JSONResponse({'source': source_guard.require_for_creation(),
                                 'network': source_guard.require_network_for_creation()})
        with patch.object(main, 'MCP_PROVIDER', unified_mcp), \
             patch.dict(os.environ, {'INTERIOR_WHOLEHOME_V2_ENABLED': '0',
                                    'VERCEL_ENV': 'production',
                                    'INTERIOR_WHOLEHOME_SOURCE_KEY': 'test-only-secret-' * 4}), \
             patch.object(main.modern_mcp, 'handle', inspect), \
             patch.object(main.request_limit, 'allow', return_value=True):
            client = TestClient(main.app, base_url='http://localhost:8000')
            r = client.post('/mcp', json={'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call',
                                        'params': {'name': 'create_design', 'arguments': {}}},
                            headers={'Mcp-Protocol-Version': '2026-07-28',
                                     'x-vercel-forwarded-for': '203.0.113.17'})
            self.assertEqual(r.status_code, 200, r.text)
            self.assertEqual(len(r.json()['source']), 64)
            self.assertEqual(len(r.json()['network']), 64)
            self.assertIsNone(source_guard.current())


if __name__ == '__main__':
    unittest.main()
