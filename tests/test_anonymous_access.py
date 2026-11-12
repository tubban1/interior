"""No-account capability tests: no database, network or OAuth secrets."""
from __future__ import annotations
import pathlib
import sys
import unittest

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"cloud"))
from engine import CloudError
from anonymous_access import issue_key,digest_for_database,authorize


class AnonymousKeyTests(unittest.TestCase):
    def test_generated_key_is_independent_and_256_bit(self):
        first, second = issue_key(), issue_key()
        self.assertRegex(first,r"^idk1_[A-Za-z0-9_-]{43}$")
        self.assertNotEqual(first,second)
        self.assertNotEqual(digest_for_database(first),digest_for_database(second))

    def test_only_digest_is_persisted(self):
        key = issue_key()
        d = digest_for_database(key)
        self.assertRegex(d,r"^[0-9a-f]{64}$")
        self.assertNotIn(key,d)
        self.assertIsNone(authorize(key,d))

    def test_wrong_or_missing_credentials_fail(self):
        key = issue_key()
        d = digest_for_database(key)
        for provided in (None,"","idk1_short","other",issue_key(),d,key+"x",key[:-1],1234):
            with self.subTest(provided=repr(provided)[:16]):
                with self.assertRaises(CloudError) as cm:
                    authorize(provided,d)
                self.assertEqual(cm.exception.code,"DESIGN_ACCESS_DENIED")
        with self.assertRaises(CloudError):
            authorize(key,None)

    def test_explicit_bad_hash_rejected(self):
        with self.assertRaises(CloudError):
            authorize(issue_key(),"0"*63)
        with self.assertRaises(CloudError):
            authorize(issue_key(),"z"*64)

if __name__ == "__main__":
    unittest.main()
