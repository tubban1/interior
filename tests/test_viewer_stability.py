"""Regression contracts for bounded Viewer height and reusable read-only URL."""
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

class ViewerStabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.css=(ROOT/"cloud/public/viewer.css").read_text()
        cls.js=(ROOT/"cloud/public/viewer.js").read_text()
        cls.html=(ROOT/"cloud/ui/viewer.html").read_text()

    def test_desktop_height_is_bounded_and_scroll_is_internal(self):
        self.assertIn("main{flex:0 0 650px",self.css)
        self.assertIn("height:650px",self.css)
        self.assertIn("min-height:0;min-width:0;overflow:hidden",self.css)
        self.assertIn("min-height:0;overflow-y:auto",self.css)
        self.assertNotIn("min-height:calc(100dvh",self.css)
        for unit in ("100vh", "100svh", "100dvh", "64svh"):
            self.assertNotIn(unit+" -",self.css)
            self.assertNotIn(unit+",",self.css)

    def test_mobile_height_has_absolute_cap(self):
        self.assertIn(".viewport{height:420px",self.css)
        self.assertIn("height:auto;min-height:0;overflow:visible",self.css)

    def test_resize_observer_is_async_and_dedupes_canvas_size(self):
        self.assertIn("new ResizeObserver(queueResize)",self.js)
        self.assertIn("requestAnimationFrame(() => { resizeFramePending = false; resize(); })",self.js)
        self.assertIn("if (w !== renderedWidth || h !== renderedHeight)",self.js)
        self.assertNotIn("new ResizeObserver(resize)",self.js)

    def test_script_cache_key_updated(self):
        self.assertIn("/viewer.js?v=20261114-iframe-height",self.html)

if __name__=="__main__": unittest.main()
