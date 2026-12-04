"""Static regression contracts for the browser-generated accent-wall artwork.

Real browser rendering is tested separately on the signed production Viewer.
"""
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]

class WallMuralBrowserContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.js=(ROOT/"cloud"/"public"/"viewer.js").read_text("utf-8")
        cls.html=(ROOT/"cloud"/"ui"/"viewer.html").read_text("utf-8")

    def test_procedural_wall_art_has_finite_known_themes_and_no_external_assets(self):
        js=self.js
        self.assertIn('function addAccentWallMural(wall, accent, ceilingCm)',js)
        self.assertIn('["hills_stars","night_sky","forest","clouds"]',js)
        self.assertIn('new THREE.ShapeGeometry(shape)',js)
        self.assertIn('function hills(h,colour,z,reverse=false)',js)
        self.assertIn('function star(x,y,r)',js)
        self.assertIn('function cloud(x,y,scale)',js)
        self.assertIn('group.userData.wallTheme=accent.theme',js)
        self.assertIn('muralHere?(accent.base_color||"#273e58")',js)
        self.assertNotIn('textureLoader.load(accent',js)
        self.assertNotIn('fetch(accent',js)

    def test_mural_obeys_opening_safety_and_wall_cutaway(self):
        js=self.js
        self.assertIn('(wall.openings||[]).length',js)
        self.assertIn('world.userData.roomWallMeshes.push(group)',js)
        self.assertIn('if(muralHere)addAccentWallMural(wall,accent,ceilingCm)',js)
        self.assertIn('wall.visible = current==="walk" || current==="plan"',js)

    def test_initial_camera_faces_the_accent_wall_from_the_room_interior(self):
        js=self.js
        self.assertIn('const accentId=planLayout?.parameters?.accent_wall?.wall_id',js)
        self.assertIn('const accentWall=(planLayout?.walls||[]).find(w=>w.id===accentId)',js)
        self.assertIn('const nx=-Math.sin(angle), nz=-Math.cos(angle)',js)
        self.assertIn('camera.position.set(target.x+extent*(nx*1.25+tx*0.40)',js)
        self.assertIn('target.z+extent*(nz*1.25+tz*0.40)',js)

    def test_floor_plan_indicates_theme_without_naming_furniture(self):
        js=self.js
        self.assertIn('planLayout.parameters?.accent_wall',js)
        self.assertIn('"data-wall-theme":accent.theme',js)
        self.assertIn('"data-wall-id":accent.wall_id',js)
        self.assertIn('const sizeText=fmtCm(it.w)+" × "+fmtCm(it.d)',js)
        self.assertIn('viewer.js?v=20261114-params',self.html)

if __name__=="__main__": unittest.main()
