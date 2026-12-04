"""Unified Room/Home/House frontend contract: no fake house completion."""
from __future__ import annotations

from pathlib import Path
import struct
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cloud"))
from wholehome.ui_runtime import editor_html


class UnifiedViewerAndBrand(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.single = (ROOT/"cloud/public/viewer.js").read_text("utf8")
        cls.whole = (ROOT/"cloud/public/wholehome-viewer.js").read_text("utf8")
        cls.embed = (ROOT/"cloud/wholehome/ui/wholehome-card-v1.html").read_text("utf8")
        cls.card = editor_html()
        cls.core = (ROOT/"cloud/public/interior-ui-core.js").read_text("utf8")
        cls.nav = (ROOT/"cloud/public/interior-navigation.js").read_text("utf8")
        cls.single_html = (ROOT/"cloud/ui/viewer.html").read_text("utf8")
        cls.whole_html = (ROOT/"cloud/ui/wholehome.html").read_text("utf8")

    def test_one_source_of_truth_for_dimensions_and_collidable_walk(self):
        for viewer in (self.single, self.whole):
            self.assertIn('import "./interior-ui-core.js"', viewer)
            self.assertIn('import "./interior-navigation.js"', viewer)
        self.assertIn("InteriorUiCore.drawCanvasCallouts", self.embed)
        self.assertIn("InteriorNavigation.create", self.embed)
        self.assertIn("InteriorUiCore = Object.freeze", self.card)
        self.assertIn("InteriorNavigation = Object.freeze", self.card)
        self.assertNotIn("INTERIOR_SHARED_UI_CORE", self.card)
        self.assertNotIn("INTERIOR_SHARED_NAVIGATION", self.card)

    def test_furniture_dimensions_are_click_to_toggle_not_every_item(self):
        self.assertIn("selectedFurnitureKey",self.single)
        self.assertIn("toggleItem(selectedFurnitureKey,found)",self.single)
        self.assertIn("if (!selectedFurnitureKey ||",self.single)
        self.assertIn('data-measured-furniture-count',self.single)
        self.assertIn("UI.toggleItem(selectedKey,chosen)",self.whole)
        self.assertIn('dataset.measuredFurnitureCount',self.whole)
        self.assertIn('const same=selectedItem===picked.id',self.embed)
        self.assertIn('selectedItem="";transform=null;draw();buttons();return;',self.embed)
        self.assertIn('scene?.items?.some(i=>i.editable',self.embed)

    def test_real_perimeter_only_and_no_interior_wall_labels(self):
        self.assertIn('w.kind === "exterior"',self.core)
        self.assertIn('perimeterSegments(outline, walls',self.core)
        self.assertIn('radius_cm',self.core)
        self.assertIn('drawCanvasCallouts(ctx,projection',self.embed)
        self.assertIn('perimeterSegmentCount',self.whole)
        self.assertIn('data-room-width-cm',self.single)
        self.assertIn('const segmentLabels=globalThis.InteriorUiCore.perimeterLabels',self.single)

    def test_walk_has_keyboard_touch_and_wall_mesh_collisions(self):
        self.assertIn('ray.intersectObjects(obstacles(), true)',self.nav)
        self.assertIn('["KeyW","KeyS","KeyA","KeyD"',self.nav)
        self.assertIn('touch-action:none',self.nav)
        self.assertIn("insidePolygon",self.nav)
        for html in (self.single_html,self.whole_html,self.embed):
            self.assertTrue("walkView" in html or "bWalk" in html)
        self.assertIn('world.userData.roomWallMeshes',self.single)
        self.assertIn('const colliders=[]',self.whole)
        self.assertIn('const colliders=[]',self.embed)

    def test_same_logo_used_in_all_entrypoints(self):
        self.assertIn('src="/logo.png"', self.single_html)
        self.assertIn('src="/logo.png"', self.whole_html)
        self.assertIn('src="https://interior.world2.co/logo.png"',self.embed)
        for page in (self.single_html,self.whole_html):
            self.assertIn('href="/favicon.png"',page)
        self.assertIn('href="https://interior.world2.co/favicon.png"',self.embed)
        for file,expected in (("logo.png",(256,256)),
                              ("favicon.png",(64,64)),
                              ("claude-directory-icon-v1.png",(460,460))):
            raw=(ROOT/"cloud/ui"/file).read_bytes()
            self.assertEqual(raw[:8],b"\x89PNG\r\n\x1a\n")
            self.assertEqual(struct.unpack(">II",raw[16:24]),expected)

    def test_real_house_scope_is_not_faked(self):
        # The platform still lacks a production-certified multiple-storey
        # interactive scene. This task does not announce a completed House.
        self.assertNotIn('full_3d_complete=true',self.card)
        self.assertNotIn('house_verified=true',self.whole)


if __name__ == "__main__":
    unittest.main()


class PackagedRuntimeTests(unittest.TestCase):
    def test_packaged_runtime_matches_static_artifacts(self):
        import base64, gzip
        from wholehome.ui_runtime_data import RUNTIMES
        for name, packed in RUNTIMES.items():
            expected=(ROOT / "cloud" / "public" / name).read_bytes()
            # Git checkouts can normalize text newlines across platforms.
            self.assertEqual(gzip.decompress(base64.b64decode(packed)).replace(b"\r\n",b"\n"),expected.replace(b"\r\n",b"\n"),name)
