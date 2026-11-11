"""The private Viewer HTML must be in the Vercel Python function, not CDN-only public/."""
from __future__ import annotations
import sys
import unittest
from pathlib import Path
from fastapi.testclient import TestClient

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
import main

class ViewerBundleTests(unittest.TestCase):
    def test_viewer_html_in_fastapi_bundle(self):
        self.assertTrue((ROOT/"cloud"/"ui"/"viewer.html").is_file())
        self.assertFalse((ROOT/"cloud"/"public"/"viewer.html").exists())
        with TestClient(main.app,base_url="https://interior.world2.co") as client:
            r=client.get("/view/imd_"+"0"*32)
            self.assertEqual(r.status_code,200,r.text[:200])
            self.assertIn('id="stage"',r.text)
            self.assertEqual(r.headers.get("Cache-Control"),"no-store")
            self.assertIn("noindex",r.headers.get("X-Robots-Tag",""))

if __name__=="__main__": unittest.main()
