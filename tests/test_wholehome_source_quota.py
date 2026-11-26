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


def call(subject=None, method="tools/call"):
    import json
    params={"name":"create_home","arguments":{}}
    if subject is not None:
        params["_meta"]={"openai/subject":subject}
    return json.dumps({"jsonrpc":"2.0","id":1,"method":method,"params":params}).encode()


CHATGPT_IP="100.31.168.162"  # in the committed chatgpt-connectors.json snapshot


class ChatGPTSubjectAndIPv6(unittest.TestCase):
    def setUp(self):
        self.env=patch.dict(os.environ,{"VERCEL_ENV":"production","INTERIOR_VIEW_SIGNING_KEY":SECRET,
                                         "INTERIOR_WHOLEHOME_SOURCE_KEY":""})
        self.env.start()
        self.addCleanup(self.env.stop)

    def ident(self, ip, body=None):
        token=source_guard.set_from_request(request("127.0.0.1",{"x-vercel-forwarded-for":ip}),body)
        try:
            return source_guard.current()
        finally:
            source_guard.reset(token)

    def test_snapshot_loaded_and_contains_probe_address(self):
        import ipaddress
        self.assertGreater(len(source_guard._chatgpt_networks()),10)
        self.assertTrue(source_guard.is_chatgpt_egress(ipaddress.ip_address(CHATGPT_IP)))
        self.assertFalse(source_guard.is_chatgpt_egress(ipaddress.ip_address("203.0.113.7")))

    def test_chatgpt_users_behind_one_egress_ip_get_separate_quotas(self):
        a=self.ident(CHATGPT_IP,call("v1/userAAAAAAAAAAAAAAAAAAAA"))
        b=self.ident(CHATGPT_IP,call("v1/userBBBBBBBBBBBBBBBBBBBB"))
        a2=self.ident(CHATGPT_IP,call("v1/userAAAAAAAAAAAAAAAAAAAA"))
        self.assertEqual(a,a2)
        self.assertNotEqual(a,b)
        self.assertNotEqual(a,self.ident(CHATGPT_IP))

    def test_subject_from_non_chatgpt_address_is_ignored(self):
        plain=self.ident("203.0.113.7")
        for subject in ("v1/forgedAAAAAAAAAAAAAAAA","v1/forgedBBBBBBBBBBBBBBBB"):
            self.assertEqual(self.ident("203.0.113.7",call(subject)),plain)

    def test_malformed_or_non_call_subject_falls_back_to_address(self):
        plain=self.ident(CHATGPT_IP)
        for body in (call("short"),call("bad subject with spaces"),call("x"*300),
                     call("v1/userAAAAAAAAAAAAAAAAAAAA",method="tools/list"),
                     b"not json",b"[]",b'{"method":"tools/call","params":{"_meta":[]}}'):
            self.assertEqual(self.ident(CHATGPT_IP,body),plain)

    def test_ipv6_bucketed_by_64(self):
        same=[self.ident(f"2001:db8:1:2::{i:x}") for i in range(1,6)]
        self.assertEqual(len(set(same)),1)
        self.assertNotEqual(same[0],self.ident("2001:db8:1:3::1"))

    def test_spoofed_subjects_do_not_bypass_network_quota_identity(self):
        from types import SimpleNamespace
        def net(ip,subject):
            request_obj=request("127.0.0.1",{"x-vercel-forwarded-for":ip})
            token=source_guard.set_from_request(request_obj,call(subject))
            try:
                return source_guard.require_for_creation(),source_guard.require_network_for_creation()
            finally:
                source_guard.reset(token)
        a=net(CHATGPT_IP,"v1/subjectA_sourceAAAAAAAAAAA")
        b=net(CHATGPT_IP,"v1/subjectB_sourceBBBBBBBBBBB")
        self.assertNotEqual(a[0],b[0])
        self.assertEqual(a[1],b[1])  # distinct GPT Actions still share one bucket
        ip2="100.31.168.174"
        self.assertEqual(a[1],net(ip2,"v1/subjectC_sourceCCCCCCCCCCC")[1])
        self.assertNotEqual(a[1],net("100.31.169.9","v1/subjectC_sourceCCCCCCCCCCC")[1])

    def test_unverified_network_creation_context_is_denied(self):
        with patch.dict(os.environ,{"VERCEL_ENV":"production"}):
            token=source_guard.set_from_request(request("127.0.0.1"),call("v1/subjectD"))
            try:
                with self.assertRaises(Exception) as e:
                    source_guard.require_network_for_creation()
                self.assertEqual(e.exception.code,"SOURCE_UNVERIFIED")
            finally:
                source_guard.reset(token)

    def test_ipv4_mapped_ipv6_matches_ipv4(self):
        self.assertEqual(self.ident("::ffff:203.0.113.7"),self.ident("203.0.113.7"))

    def test_dedicated_source_key_preferred(self):
        base=self.ident("203.0.113.7")
        with patch.dict(os.environ,{"INTERIOR_WHOLEHOME_SOURCE_KEY":"dedicated-source-quota-key-"*2}):
            self.assertNotEqual(self.ident("203.0.113.7"),base)


if __name__=="__main__":
    unittest.main()
