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

    def test_production_viewer_urls_use_canonical_host(self):
        from unittest.mock import patch
        with patch.dict(os.environ, {"VERCEL_ENV":"production",
                                      "VERCEL_URL":"interior-agent-preview-1234.vercel.app",
                                      "INTERIOR_PUBLIC_BASE_URL":"https://outdated-preview.vercel.app"}):
            self.assertEqual(self.server._public_base_url(),
                             "https://interior.world2.co")
        with patch.dict(os.environ, {"VERCEL_ENV":"preview",
                                      "VERCEL_URL":"interior-agent-preview-new.vercel.app",
                                      "INTERIOR_PUBLIC_BASE_URL":""}):
            self.assertEqual(self.server._public_base_url(),
                             "https://interior-agent-preview-new.vercel.app")

    def test_viewer_html_and_module_exist_without_creator_key(self):
        r=self.client.get("/v2/view/"+self.handle)
        self.assertEqual(r.status_code,200)
        self.assertNotIn('type="importmap"',r.text)
        self.assertIn('src="/interior-three-runtime.js"',r.text)
        self.assertNotIn('????????',r.text)
        # Vercel extracts cloud/public/* as root static files. A lambda
        # FileResponse('/var/task/public/wholehome-viewer.js') failed with 500.
        self.assertIn('src="/wholehome-viewer.js"',r.text)
        self.assertIn("\u623f\u95f4\u4e0e\u5bb6\u5177",r.text)
        self.assertIn('lang="zh-CN"',r.text)
        self.assertNotIn("project_key",r.text)
        legacy=self.client.get("/v2/wholehome-viewer.js", follow_redirects=False)
        self.assertEqual(legacy.status_code,307)
        self.assertEqual(legacy.headers["location"],"/wholehome-viewer.js")
        # The static deployment must expose this exact path (independent
        # smoke test hits actual Vercel Preview HTTP 200).
        script=(ROOT/"cloud/public/wholehome-viewer.js").read_text("utf8")
        self.assertIn("GLTFLoader",script)
        self.assertIn("door_swing",script)
        self.assertLess(script.index('status.dataset.renderStarted="yes"'),script.index("const loader=new GLTFLoader()"))
        self.assertLess(script.index("renderer.render(scene,camera)"),script.index('status.dataset.renderStarted="yes"'))
        self.assertIn("Math.min(4,items.length)",script)

    def test_embedded_editor_csp_limits_asset_hosts(self):
        # Security review must not grant the widget access to EVERY Blob tenant.
        import urllib.parse
        manifest=json.loads((ROOT/"cloud/manifest.json").read_text("utf8"))
        hosts={urllib.parse.urlsplit(a["public_url"]).hostname for a in manifest["assets"]
               if a.get("reviewed") and a.get("public_url")}
        self.assertEqual(hosts, {"vlwyg51hasygvszb.public.blob.vercel-storage.com"})
        csp_source=(ROOT/"cloud/wholehome/mcp_tools.py").read_text("utf8")
        self.assertIn("https://vlwyg51hasygvszb.public.blob.vercel-storage.com",csp_source)
        self.assertNotIn("https://*.public.blob.vercel-storage.com",csp_source)

    def test_native_editor_localization_and_no_3d_progress_corruption(self):
        import re
        editor=(ROOT/"cloud/wholehome/ui/wholehome-card-v1.html").read_text("utf8")
        self.assertIn('<html lang="en">',editor)
        self.assertIn("window.openai?.locale",editor)
        self.assertIn("ui/notifications/host-context-changed",editor)
        self.assertIn("localeOverride",editor)
        self.assertIn("localeSelect",editor) if "localeSelect" in editor else self.assertIn("localeControl",editor)
        self.assertNotIn("????????",editor)
        self.assertIn("modelsLoadingErrors",editor)
        self.assertIn('id="messageDetails"',editor)
        self.assertIn('id="gateDetails"',editor)
        self.assertIn('id="gapDetails"',editor)
        start=editor.index("const WORDS={")
        finish=editor.index("let lang=",start)
        dictionary=editor[start:finish]
        en=dictionary.split("  en:{",1)[1].split("  zh:{",1)[0]
        zh=dictionary.split("  zh:{",1)[1].split("WORDS.de=",1)[0]
        labels=lambda text:set(re.findall(r'([A-Za-z]\w*):"[^"]*"',text))
        english,chinese=labels(en),labels(zh)
        self.assertEqual(english,chinese)
        self.assertGreater(len(english),45)
        for locale in ("de","fr"):
            translated=re.search(r"WORDS\."+locale+r"=(\{[^\n]+\});",dictionary)
            self.assertIsNotNone(translated)
            self.assertEqual(english,set(json.loads(translated.group(1))))
        referenced=set(re.findall(r'data-i18n(?:-placeholder|-aria)?="([^"]+)"',editor))
        referenced.update(re.findall(r'\bt\("([^"]+)"',editor))
        referenced.update(re.findall(r'\bnote\("([^"]+)"',editor))
        self.assertFalse(referenced-english,referenced-english)
        # Scene names and user-entered data remain data, not hardcoded UI copy.
        self.assertIn("semantic",editor.lower())

    def test_mcp_transport_uses_verified_source_not_client_claim(self):
        from wholehome import integration, source_guard
        from unittest.mock import patch
        from fastapi.testclient import TestClient
        brief = {"schema":"interior.wholehome.brief.v0", "target_area_m2":200,
                 "rooms":{"entry":1,"living":1,"dining":1,"kitchen":1,
                          "master_bedroom":1,"bedroom":3,"bathroom":2}}
        payload = {"jsonrpc":"2.0","id":17,"method":"tools/call",
                   "params":{"name":"create_home","arguments":{"brief":brief}}}
        with patch.dict(os.environ, {"VERCEL_ENV":"preview"}):
            with patch.object(integration,"create",
                              return_value={"ok":True,"project_id":"test"}) as creator:
                with TestClient(self.server.app,base_url="http://127.0.0.1:8000") as client:
                    result = client.post("/mcp",json=payload, headers={
                        "accept":"application/json, text/event-stream",
                        "x-vercel-forwarded-for":"203.0.113.91",
                        "x-forwarded-for":"8.8.8.8"})
                    self.assertEqual(result.status_code,200,result.text)
                    self.assertEqual(creator.call_count,1)
                    self.assertEqual(creator.call_args.args[-2],
                                     source_guard._hash_address("203.0.113.91"))
                    self.assertEqual(creator.call_args.args[-1],
                                     source_guard._digest(source_guard._network_label(
                                         source_guard._parse("203.0.113.91"))))
                    # Clients cannot invent X-Forwarded-For to evade Vercel's
                    # attested source identity; missing provider header closes.
                    creator.reset_mock()
                    denied = client.post("/mcp",json=payload,headers={
                        "accept":"application/json, text/event-stream",
                        "x-forwarded-for":"203.0.113.92"})
                    self.assertEqual(denied.status_code,200,denied.text)
                    self.assertIn("SOURCE_UNVERIFIED",denied.text)
                    creator.assert_not_called()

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
