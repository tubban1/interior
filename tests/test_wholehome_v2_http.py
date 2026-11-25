"""V2 HTTP authorization and static 3D Viewer tests; no database writes."""
from __future__ import annotations
import json
import os
import pathlib
import sys
import unittest
from unittest.mock import patch

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"cloud"))
from wholehome import scene, view_access


class WholeHomeHTTP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.handle="imp_"+"c"*32
        cls.fixture=json.loads((ROOT/"docs/wholehome/m2/m2_200_4b2l2b_v1.result.json").read_text("utf8"))
        cls.scope=patch.dict(os.environ, {
            "INTERIOR_WHOLEHOME_V2_ENABLED":"1",
            "INTERIOR_VIEW_SIGNING_KEY":"local-qa-test-"*4,
        })
        cls.scope.start()
        # Import after flag is set so the HTTP routes are registered.
        import importlib
        import main
        # Full unittest discovery may have imported main before the flag was set.
        main = importlib.reload(main)
        cls.server=main
        from fastapi.testclient import TestClient
        cls.client=TestClient(main.app)

    @classmethod
    def tearDownClass(cls):
        cls.client.close()
        cls.scope.stop()
        # Restore the flag-off module for suites that import main after this class.
        import importlib
        importlib.reload(cls.server)

    def test_missing_capability_does_not_disclose_scene(self):
        r=self.client.get("/api/v2/scene/"+self.handle)
        self.assertEqual(r.status_code,403)
        self.assertNotIn("glb_url",r.text)
        self.assertEqual(r.headers.get("Cache-Control"),"no-store")

    def test_wrong_handle_rejected(self):
        token=view_access.issue(self.handle)
        r=self.client.get("/api/v2/scene/"+"imp_"+"d"*32,
                           headers={"X-Viewer-Capability":token})
        self.assertEqual(r.status_code,403)

    def test_viewer_html_and_module_exist_without_creator_key(self):
        r=self.client.get("/v2/view/"+self.handle)
        self.assertEqual(r.status_code,200)
        self.assertIn('type="importmap"',r.text)
        self.assertIn('/v2/wholehome-viewer.js',r.text)
        self.assertNotIn("project_key",r.text)
        module=self.client.get("/v2/wholehome-viewer.js")
        self.assertEqual(module.status_code,200)
        self.assertIn("GLTFLoader",module.text)
        self.assertIn("door_swing",module.text)

    def test_signed_view_returns_real_scene_structure(self):
        token=view_access.issue(self.handle)
        payload=scene.project(self.fixture)
        def fake_public(handle, bearer):
            if not view_access.authorize(handle,bearer):
                raise PermissionError("denied")
            return payload
        with patch.object(self.server.home_v2, "public_scene", side_effect=fake_public):
            r=self.client.get("/api/v2/scene/"+self.handle,
                              headers={"X-Viewer-Capability":token})
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.json()["schema"],"interior.wholehome.scene.v2")
        self.assertEqual(len(r.json()["items"]),39)

    def test_malformed_view_handle_is_rejected(self):
        self.assertEqual(self.client.get("/v2/view/bad").status_code,404)


if __name__=="__main__":
    unittest.main()
