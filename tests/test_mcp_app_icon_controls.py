"""Icon-first MCP App and Viewer UI contracts.

These tests do not replace visual QA in a browser. They protect the deployed
tool-card HTML resource from regressions to text-heavy controls, inaccessible
icon-only buttons and accidental external icon dependencies.
"""
from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class UIParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active_controls = []
        self.controls = {}
        self.icon_references = set()
        self.symbols = set()
        self.external_scripts = []

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if tag in ("button", "a") and (data.get("id") or data.get("class") == "iconLink"):
            key = data.get("id", "iconLink")
            self.controls[key] = {"attrs": data, "text": "", "icons": []}
            self.active_controls.append((tag, key))
        if tag == "symbol":
            self.symbols.add(data.get("id"))
        if tag == "script" and data.get("src"):
            self.external_scripts.append(data["src"])
        if tag == "use":
            ref = data.get("href")
            self.icon_references.add(ref)
            if self.active_controls:
                self.controls[self.active_controls[-1][1]]["icons"].append(ref)

    def handle_endtag(self, tag):
        if self.active_controls and tag == self.active_controls[-1][0]:
            self.active_controls.pop()

    def handle_data(self, data):
        if self.active_controls:
            self.controls[self.active_controls[-1][1]]["text"] += data


class IconControlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.card_html = (ROOT / "cloud/ui/scene-card-v1.html").read_text("utf-8")
        cls.viewer_html = (ROOT / "cloud/ui/viewer.html").read_text("utf-8")
        cls.css = (ROOT / "cloud/public/viewer.css").read_text("utf-8")
        cls.app = UIParser()
        cls.app.feed(cls.card_html)
        cls.viewer = UIParser()
        cls.viewer.feed(cls.viewer_html)

    def test_card_mode_buttons_are_named_icons_not_opaque_clickables(self):
        for name, label, icon in [
            ("floor", "平面布局", "#ic-plan"),
            ("iso", "立体示意", "#ic-cube"),
            ("open", "打开交互式 3D Viewer", "#ic-open"),
        ]:
            with self.subTest(name=name):
                b = self.app.controls[name]
                self.assertEqual(b["attrs"]["aria-label"], label)
                self.assertEqual(b["attrs"]["title"], label)
                self.assertIn(icon, self.app.icon_references)
                self.assertIn(icon[1:], self.app.symbols)
                self.assertEqual(b["text"].strip(), "")
        self.assertIn('role="group" aria-label="预览模式"', self.card_html)
        self.assertIn('button:focus-visible{outline:', self.card_html)
        self.assertIn('aria-pressed="true"', self.card_html)
        self.assertIn('aria-pressed="false"', self.card_html)

    def test_viewer_switch_and_about_are_icon_first_and_accessible(self):
        for name, label, icon in [
            ("interiorView", "3D room", "#ic-cube"),
            ("planView", "Floor plan", "#ic-plan"),
            ("iconLink", "About Interior", "#ic-info"),
        ]:
            with self.subTest(name=name):
                control = self.viewer.controls[name]
                self.assertEqual(control["attrs"]["aria-label"], label)
                self.assertEqual(control["attrs"]["title"], label)
                self.assertIn(icon, self.viewer.icon_references)
                self.assertEqual(control["text"].strip(), "")
        self.assertIn('a:focus-visible,button:focus-visible', self.css)
        self.assertIn('width:44px;height:44px', self.css)
        self.assertIn('width:42px;height:42px', self.css)
        self.assertIn('id="planDimensions"', self.viewer_html)
        # Vercel's static CSS path may be cached for an hour. A release key
        # prevents giant unstyled SVGs when only HTML refreshed.
        self.assertIn('href="/viewer.css?v=20261114-icons"', self.viewer_html)

    def test_furniture_selector_has_icon_and_full_disambiguating_label(self):
        self.assertIn('function itemIcon(family)', self.card_html)
        self.assertIn('b.appendChild(itemIcon(o.family))', self.card_html)
        self.assertIn('b.setAttribute("title",label(o.family)', self.card_html)
        self.assertIn('b.setAttribute("aria-label","选择家具："', self.card_html)
        self.assertIn('name.textContent=label(o.family)', self.card_html)
        self.assertIn('b.setAttribute("aria-pressed",selected===o.id?', self.card_html)
        self.assertIn('context.fillText(label(object.family)', self.card_html)

    def test_editor_controls_use_host_tool_bridge_and_never_embed_owner_key(self):
        html=self.card_html
        for label in ("将选中家具旋转90度","取消未保存的家具修改",
                      "验证并保存家具修改"):
            self.assertIn('aria-label="'+label+'"',html)
        self.assertIn('method==="ui/notifications/tool-input"',html)
        self.assertIn('window.openai?.toolInput',html)
        self.assertIn('name:"refine_design"',html)
        self.assertIn('name:"get_scene"',html)
        self.assertIn('await request("ui/message",{role:"user"',html)
        self.assertIn('offset_cm:[Math.round((x-mid[0])*10)/10',html)
        self.assertIn('yaw_quadrant:',html)
        self.assertIn('修改已验证并保存',html)
        self.assertIn('当前预览尚未写入',html)
        self.assertIn('Never render,',html)
        self.assertNotIn('localStorage',html)
        self.assertNotIn('sessionStorage',html)
        self.assertNotIn('fetch(',html)
        self.assertIn('canvas.addEventListener("pointerdown"',html)
        self.assertIn('canvas.addEventListener("pointermove"',html)

    def test_mcp_resource_keeps_isolated_messaging_not_external_scripts(self):
        self.assertEqual(self.app.external_scripts, [])
        self.assertIn('window.parent.postMessage({jsonrpc:"2.0"', self.card_html)
        self.assertIn('if(event.source!==window.parent)return;', self.card_html)
        self.assertIn('await request("ui/open-link",{url})', self.card_html)
        self.assertIn('window.addEventListener("message"', self.card_html)
        self.assertIn('open").disabled=!valid;', self.card_html)
        # Preserve Viewer button IDs and their existing event wiring.
        js = (ROOT / "cloud/public/viewer.js").read_text("utf-8")
        self.assertIn('btn3d.addEventListener("click", () => chooseView("interior"))', js)
        self.assertIn('btnPlan.addEventListener("click", () => chooseView("plan"))', js)


if __name__ == "__main__":
    unittest.main()
