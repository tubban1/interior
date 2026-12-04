"""Guard the browser viewer PBR environment vs flat black metal regression."""
import unittest
from pathlib import Path

class ViewerPBREnvironmentTests(unittest.TestCase):
    def test_viewer_has_pmrem_for_metal_and_preserves_pbr_glb(self):
        source=(Path(__file__).resolve().parents[1]/"cloud/public/viewer.js").read_text(encoding="utf8")
        for marker in (
            "RoomEnvironment", "new THREE.PMREMGenerator(renderer)",
            "world.environment = envGenerator.fromScene(envScene).texture",
            "THREE.ACESFilmicToneMapping", "THREE.SRGBColorSpace",
            "new GLTFLoader()", "Promise.allSettled", "loadWarning",
        ):
            with self.subTest(marker=marker): self.assertIn(marker,source)
        self.assertIn("renderer.toneMappingExposure = 0.95",source)
        self.assertNotIn("new THREE.HemisphereLight(0xffffff, 0xb5aa95, 3.1)",source)
        self.assertNotIn("new THREE.DirectionalLight(0xfff4df, 2.2)",source)
        self.assertIn("envGenerator.dispose()",source)

    def test_room_cutaway_keeps_loaded_furniture_visible(self):
        source=(Path(__file__).resolve().parents[1]/"cloud/public/viewer.js").read_text(encoding="utf8")
        # Viewer's physical room walls obstructed every approved furniture GLB
        # when viewed from +X/+Z.  The camera-facing walls must be hidden while
        # the far two walls and the ground remain.
        for exact in (
            "function syncCutawayWalls()",
            "syncCutawayWalls();",
            "world.userData.roomWallMeshes = [];",
            "world.userData.roomWallMeshes.push(brick);",
            'wall.visible = current==="walk" || current==="plan"',
            "(dx*vx+dz*vz) <= 0.08*viewLength*wallLength",
        ):
            with self.subTest(required=exact):self.assertIn(exact,source)
        self.assertIn('+" × "+',source)

if __name__=="__main__": unittest.main()
