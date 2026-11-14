"""Agent-side semantic evidence, concept-first and fulfillment honesty."""
from __future__ import annotations
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"cloud"))
import agent_service
import engine


class DesignBriefTests(unittest.TestCase):
    def test_unsurveyed_tea_room_is_only_concept_not_persisted(self):
        brief={
            "purpose":"tea_room","style":"modern Song",
            "palette":["oak","cream"],"capacity":4,
            "must_have":["??","4???","????","??"],
            "measurement_status":"unknown",
            "evidence_summary":"The Agent, not MCP, interpreted a reference image."
        }
        concept=agent_service.prepare_design("Design a modern Song tea room",brief=brief)
        self.assertEqual(concept["status"],"concept")
        self.assertIs(concept["saved"],False)
        self.assertEqual(concept["completion"],"concept_only")
        self.assertEqual(concept["brief"],brief)
        self.assertNotIn("design_id",concept)
        self.assertIn("room_width_cm",concept["required"])

    def test_agent_brief_does_not_accept_media_or_unbounded_fields(self):
        for value in (
            {"image_url":"http://private.local/resource"},
            {"capacity":999}, {"measurement_status":"guessed_but_verified"},
            {"must_have":["x"]*13}, {"style":"a"*401}, ["not a brief"],
        ):
            with self.subTest(value=str(value)[:50]):
                with self.assertRaises(engine.CloudError):
                    agent_service.normalized_brief(value)

    def test_cannot_claim_furnished_without_all_required_items(self):
        brief={"must_have":["\u8336\u684c","\u5ea7\u4f4d","\u8336\u5177\u6536\u7eb3","\u7eff\u690d"]}
        self.assertEqual(agent_service.completion_state([],brief),"room_shell_only")
        partial=[{"family":"table"},{"family":"chair"}]
        self.assertEqual(agent_service.completion_state(partial,brief),"partially_furnished")
        self.assertEqual(agent_service.missing_requirements(brief,partial),
                         ["\u8336\u5177\u6536\u7eb3","\u7eff\u690d"])
        complete=partial+[{"family":"cabinet"},{"family":"plant"}]
        self.assertEqual(agent_service.completion_state(complete,brief),"furnished_scene")

    def test_children_bedroom_requirements_match_actual_child_furniture(self):
        brief={"must_have":["儿童床", "可调节书桌", "衣柜", "玩具收纳"]}
        partial=[{"family":"child_bed"}, {"family":"children_desk"}]
        self.assertEqual(agent_service.missing_requirements(brief,partial),
                         ["衣柜", "玩具收纳"])
        full=partial+[{'family':'wardrobe'},{'family':'toy_storage'}]
        self.assertEqual(agent_service.completion_state(full,brief),"furnished_scene")
        self.assertEqual(agent_service.missing_requirements(
            {"must_have":["床头柜"]}, [{"family":"bed"}]), ["床头柜"])

    def test_browser_viewer_truthfully_shows_incomplete_scene(self):
        from pathlib import Path
        root=Path(__file__).resolve().parents[1]
        source=(root/"cloud"/"public"/"viewer.js").read_text(encoding="utf-8")
        html=(root/"cloud"/"ui"/"viewer.html").read_text(encoding="utf-8")
        for marker in ("room_shell_only","partially_furnished",
                       "Promise.allSettled","loadWarning"):
            self.assertIn(marker,source)
        self.assertIn('id="designStatus"',html)
        self.assertIn('id="roomFootprint"',html)

    def test_tea_room_uses_functional_dining_layout_roles(self):
        self.assertEqual(agent_service._infer_room("Modern tea room",{}),"dining")
        self.assertEqual(agent_service._infer_room("\u5b8b\u5f0f\u8336\u5ba4\uff0c\u56db\u4e2a\u5ea7\u4f4d",{}),"dining")

if __name__=="__main__":
    unittest.main()
