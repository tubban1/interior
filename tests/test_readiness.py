import asyncio,sys,unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"cloud"))
import main,engine

class ReadinessTests(unittest.TestCase):
    def test_db_unavailable_503_does_not_claim_ready(self):
        def broken():
            raise engine.CloudError("STORAGE_UNAVAILABLE","DB missing")
        with patch.object(main.store,"db_connection",side_effect=broken):
            result=asyncio.run(main.readiness())
            self.assertEqual(result.status_code,503)

    def test_db_and_catalog_present_ready(self):
        class MockCursor:
            def execute(self,statement):self.query=statement
            def fetchone(self):return (1,)
            def __enter__(self):return self
            def __exit__(self,*args):pass
        class MockConn:
            def cursor(self):return MockCursor()
        @contextmanager
        def fake_connection():yield MockConn()
        with patch.object(main.store,"db_connection",side_effect=fake_connection):
            result=asyncio.run(main.readiness())
            self.assertEqual(result.status_code,200)
            self.assertIn(b'"status":"ready"',result.body)

if __name__=="__main__":unittest.main()
