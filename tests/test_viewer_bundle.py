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
        # No context-managed TestClient here: this module is executed after
        # the MCP handshake integration suite, whose FastMCP lifespan is
        # single-use per interpreter. GET /view needs no session manager.
        client=TestClient(main.app,base_url="https://interior.world2.co")
        r=client.get("/view/imd_"+"0"*32)
        self.assertEqual(r.status_code,200,r.text[:200])
        self.assertIn('id="stage"',r.text)
        self.assertIn('/viewer.js?v=20261114-params',r.text)
        self.assertIn('/viewer.css?v=20261114-icons',r.text)
        self.assertEqual(r.headers.get("Cache-Control"),"no-store")
        # JS/CSS used to be cached for one hour, leaving opaque walls visible
        # even after a deployment fixed camera-aware cutaway rendering.
        js=client.get("/viewer.js")
        self.assertEqual(js.status_code,200)
        self.assertEqual(js.headers.get("Cache-Control"),"no-store")
        self.assertIn("syncCutawayWalls()",js.text)
        self.assertIn('applyVerifiedMaterials',js.text)
        appearance=client.get("/item_appearance.js")
        self.assertEqual(appearance.status_code,200)
        self.assertIn('Interior/sofa_fabric',appearance.text)
        self.assertIn('neutralizeColorTexture',appearance.text)
        css=client.get("/viewer.css")
        self.assertEqual(css.status_code,200)
        self.assertEqual(css.headers.get("Cache-Control"),"no-store")
        self.assertIn("noindex",r.headers.get("X-Robots-Tag",""))

    def test_viewer_modules_have_no_bare_imports(self):
        # The page has no import map, so one bare specifier such as "three"
        # stops the whole Viewer from loading.
        import re
        pending,seen=["viewer.js"],set()
        while pending:
            name=pending.pop()
            if name in seen:continue
            seen.add(name)
            source=(ROOT/"cloud"/"public"/name).read_text(encoding="utf-8")
            for spec in re.findall(r'^\s*import\s+(?:[^"\';]*?from\s+)?["\']([^"\']+)["\']',source,re.M):
                self.assertTrue(spec.startswith("./"),name+" imports "+spec)
                pending.append(spec[2:])
        self.assertIn("item_appearance.js",seen)

    def test_authorized_view_fetches_real_scene_and_glb_url(self):
        # Regression: the old handler invoked an undefined _work function and
        # swallowed NameError as SCENE_UNAVAILABLE/404 for every valid draft.
        from unittest.mock import patch
        client=TestClient(main.app,base_url="https://interior.world2.co")
        handle="imd_"+"a"*32
        glb_url="https://vlwyg51hasygvszb.public.blob.vercel-storage.com/interior/bar_table/rect/1.0.0/"+"3b486cc9e44505b84592be3ee26fa28ab6de0c1e66dca7c29b1cf1a732d6683e"+".glb"
        row={
            "handle":handle,"version":2,"title":"Actual GLB viewer",
            "expires_at":"2026-12-14T00:00:00+00:00",
            "data":{"intent":{"brief":{},"assumptions":[]}},
            "layout":{"outline_cm":[[0,0],[500,0],[500,400],[0,400]],
                      "walls":[],"parameters":{"ceiling":{"height_cm":260},
                      "room_function":"dining","surfaces":{}}},
            "solution":{"items":[{"id":"bar_table_01","family":"bar_table",
                     "form":"rect","glb_url":glb_url,
                     "position_cm":[250,200,0],"rotation_deg":0,
                     "asset_id":"table_ready","extent_xy_cm":[100,50]}]}
        }
        with patch.object(main.view_access,"authorize",return_value=True), \
             patch.object(main.store,"get",return_value=row) as fetch:
            response=client.get("/api/view/"+handle,
                                headers={"X-Viewer-Capability":"signed-test"})
        self.assertEqual(response.status_code,200,response.text)
        self.assertTrue(response.json()["ok"])
        self.assertEqual(response.json()["solution"]["items"][0]["glb_url"],glb_url)
        fetch.assert_called_once_with(handle)

    def test_viewer_read_does_not_bypass_capability(self):
        from unittest.mock import patch
        client=TestClient(main.app,base_url="https://interior.world2.co")
        handle="imd_"+"b"*32
        with patch.object(main.view_access,"authorize",return_value=False), \
             patch.object(main.store,"get") as fetch:
            response=client.get("/api/view/"+handle)
        self.assertEqual(response.status_code,403)
        fetch.assert_not_called()

if __name__=="__main__": unittest.main()
