"""Floor-plan measurement UI contract and security regression tests.

The numeric visual layout is additionally exercised in real desktop/mobile
Chrome with a solver-produced semicircle and four QA-approved furniture GLBs.
"""
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

class FloorPlanDimensionsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.view=(ROOT/"cloud/ui/viewer.html").read_text(encoding="utf-8")
        cls.js=(ROOT/"cloud/public/viewer.js").read_text(encoding="utf-8")
        cls.css=(ROOT/"cloud/public/viewer.css").read_text(encoding="utf-8")

    def test_svg_overlay_hidden_unless_floor_plan_selected(self):
        self.assertIn('id="planDimensions"',self.view)
        self.assertIn('class="planDimensions"',self.view)
        self.assertIn('role="img" hidden',self.view)
        self.assertIn('.planDimensions[hidden]{display:none}',self.css)
        self.assertIn('pointer-events:none',self.css)
        self.assertIn('planDimensions.toggleAttribute("hidden", !plan)',self.js)
        self.assertIn('btnPlan.addEventListener("click"',self.js)

    def test_room_length_and_width_from_real_outline(self):
        self.assertIn('const outline = planLayout.outline_cm',self.js)
        self.assertIn('const xmin = Math.min(...xs), xmax = Math.max(...xs)',self.js)
        self.assertIn('const ymin = Math.min(...ys), ymax = Math.max(...ys)',self.js)
        self.assertIn('label(((xmax-xmin)/100).toFixed(2),hMid.x,hMid.y)',self.js)
        self.assertIn('label(((ymax-ymin)/100).toFixed(2),vMid.x,vMid.y,{vertical:true})',self.js)
        self.assertIn('data-room-width-cm',self.js)
        self.assertIn('data-room-depth-cm',self.js)
        self.assertNotIn('"总宽 8.00 m"',self.js)
        self.assertNotIn('"总深 4.00 m"',self.js)

    def test_each_furniture_uses_true_rotated_footprint(self):
        self.assertIn('for (const item of planItems)',self.js)
        self.assertIn('const pos=item.position_cm, extent=item.extent_xy_cm',self.js)
        self.assertIn('const sizeText=fmtCm(it.w)+" × "+fmtCm(it.d)',self.js)
        self.assertIn('"data-unit":"cm"',self.js)
        self.assertIn('const cardH=25',self.js)
        self.assertNotIn('nameText.textContent=itemTitle',self.js)
        self.assertNotIn('长 ",',self.js)
        self.assertIn('data-measured-item',self.js)
        self.assertIn('data-measured-furniture-count',self.js)
        self.assertIn('planItems = rows',self.js)
        # extent_xy_cm is already the rotated axis-aligned bounding footprint.
        self.assertNotIn('Math.cos(item.rotation_deg)',self.js)

    def test_measurements_follow_camera_and_fit_mobile(self):
        self.assertIn('orbit.addEventListener("change", queueFloorPlanDimensions)',self.js)
        self.assertEqual(self.js.count('orbit.addEventListener("change", queueFloorPlanDimensions)'),2)
        self.assertIn('queueFloorPlanDimensions();',self.js)
        self.assertIn('const horizontalPaddingM = w < 600 ? 3.4 : 1.6',self.js)
        self.assertIn('new THREE.Vector3(toM(x), 0.03, -toM(y)).project(camera)',self.js)
        self.assertIn('planDimensions.setAttribute("viewBox"',self.js)

if __name__=="__main__": unittest.main()
