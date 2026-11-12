"""Cross-host S6 relay preflight tests; never open sockets."""
import argparse
import hashlib
from pathlib import Path
import tempfile
import unittest

from tools.production import qa_relay

class RelayPreflightTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.d=Path(self.tmp.name)
        self.glb=self.d/"item.glb"
        self.glb.write_bytes(b"fake glb bytes used only to prove preflight hashing")
        self.token=self.d/"token"
        self.token.write_text("abc123"*12)
        self.args=argparse.Namespace(url="https://127.0.0.1:9999",
            token_file=str(self.token),ca_cert=str(self.d/"missing-cert"))
        self.sha=hashlib.sha256(self.glb.read_bytes()).hexdigest()
    def tearDown(self):
        self.tmp.cleanup()
    def test_mismatched_sha_rejected_before_network(self):
        with self.assertRaisesRegex(ValueError,"sha mismatch"):
            qa_relay.send(self.args,"candidate-one",self.glb,"f"*64)
    def test_path_traversal_rejected_before_network(self):
        with self.assertRaisesRegex(ValueError,"Bad task identity"):
            qa_relay.send(self.args,"../escape",self.glb,self.sha)
    def test_cannot_send_without_https(self):
        self.args.url="http://127.0.0.1:9999"
        with self.assertRaisesRegex(ValueError,"HTTPS"):
            qa_relay.send(self.args,"candidate-one",self.glb,self.sha)
    def test_missing_token_rejected(self):
        self.token.write_text("weak")
        with self.assertRaisesRegex(ValueError,"token"):
            qa_relay.secret(self.token)

if __name__=="__main__":
    unittest.main()
