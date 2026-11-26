"""Trusted origin identities: no client-provided ID, spoofed headers or project-key bypass."""
from __future__ import annotations
import os
import pathlib
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch

ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
from wholehome import source_guard

SECRET="trusted-source-test-hmac-secret-"*3


def request(ip="127.0.0.1", headers=None):
    return SimpleNamespace(client=SimpleNamespace(host=ip), headers=headers or {})


class SourceIdentity(unittest.TestCase):
    def test_local_uses_socket_peer_not_forwarded_header(self):
        with patch.dict(os.environ,{"INTERIOR_VIEW_SIGNING_KEY":SECRET},clear=False):
            with patch.dict(os.environ,{"VERCEL_ENV":""}):
                a=source_guard.from_request(request("192.0.2.8",{"x-forwarded-for":"198.51.100.50",
                                                   "x-vercel-forwarded-for":"203.0.113.5"}))
                b=source_guard.from_request(request("192.0.2.8"))
                c=source_guard.from_request(request("192.0.2.9"))
        self.assertEqual(a,b)
        self.assertNotEqual(a,c)
        self.assertEqual(len(a),64)

    def test_preview_fails_closed_without_vercel_attested_header(self):
        with patch.dict(os.environ,{"VERCEL_ENV":"preview","INTERIOR_VIEW_SIGNING_KEY":SECRET}):
            self.assertIsNone(source_guard.from_request(request("127.0.0.1",
                                                    {"x-forwarded-for":"198.51.100.5"})))
            self.assertIsNone(source_guard.from_request(request("127.0.0.1",
                                                    {"x-vercel-forwarded-for":"192.0.2.2, 203.0.113.5"})))
            verified=source_guard.from_request(request("127.0.0.1",
                                                    {"x-vercel-forwarded-for":"2001:db8::abcd"}))
            self.assertEqual(len(verified),64)

    def test_source_context_scoped_and_fail_closed(self):
        with patch.dict(os.environ,{"INTERIOR_VIEW_SIGNING_KEY":SECRET, "VERCEL_ENV":""}):
            source=source_guard.from_request(request("192.0.2.3"))
            token=source_guard.set_from_request(request("192.0.2.3"))
            try:
                self.assertEqual(source_guard.require_for_creation(),source)
            finally:
                source_guard.reset(token)
            with self.assertRaises(Exception) as ctx:
                source_guard.require_for_creation()
            self.assertEqual(ctx.exception.code,"SOURCE_UNVERIFIED")

    def test_vercel_uses_only_platform_attested_field(self):
        with patch.dict(os.environ,{"VERCEL_ENV":"production","INTERIOR_VIEW_SIGNING_KEY":SECRET}):
            trusted=source_guard.from_request(request("127.0.0.1", {
                "x-vercel-forwarded-for":"203.0.113.11","x-forwarded-for":"6.6.6.6"}))
            other=source_guard.from_request(request("127.0.0.1",{
                "x-vercel-forwarded-for":"203.0.113.11","x-forwarded-for":"7.7.7.7"}))
            different=source_guard.from_request(request("127.0.0.1",{
                "x-vercel-forwarded-for":"203.0.113.12"}))
            self.assertEqual(trusted,other)
            self.assertNotEqual(trusted,different)


if __name__=="__main__":
    unittest.main()
