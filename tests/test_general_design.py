"""Open-domain Interior acceptance: NO residential room/type or fixed area presets.

The Agent supplies semantic uses and proposed geometry. The authoritative
WallGraph validates exact shared walls, access, G1-G8, and published GLBs.
No production DB writes; create path uses a fake authorized store.
"""
from __future__ import annotations

import copy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "cloud"))

from pydantic import ValidationError
import general_design
import unified_design as design
from wholehome import validator, scene, ops
from wholehome.furnish import engine


def program(*, domain="creative_workspace", shape="two_rooms", empty=True):
    if shape == "two_rooms":
        spaces = [
            {"id": "gallery", "purpose": "handmade ceramics display and retail",
             "name": "Handmade ceramics gallery",
             "boundary_cm": [[0, 0], [500, 0], [500, 450], [0, 450]]},
            {"id": "workshop", "purpose": "ceramics kiln and glazing production",
             "name": "Ceramics studio",
             "boundary_cm": [[500, 0], [800, 0], [800, 450], [500, 450]]},
        ]
        links = [
            {"id": "main_entry", "from_space": "gallery", "entrance": True},
            {"id": "between_spaces", "from_space": "gallery", "to_space": "workshop"},
        ]
    elif shape == "u_shaped":
        spaces = [
            {"id": "west_gallery", "purpose": "art exhibition west wing",
             "boundary_cm": [[0, 0], [300, 0], [300, 600], [0, 600]]},
            {"id": "reception", "purpose": "event registration and exhibition lobby",
             "boundary_cm": [[300, 0], [600, 0], [600, 300], [300, 300]]},
            {"id": "east_gallery", "purpose": "sculpture exhibition east wing",
             "boundary_cm": [[600, 0], [900, 0], [900, 600], [600, 600]]},
        ]
        links = [
            {"id": "main_entry", "from_space": "reception", "entrance": True},
            {"id": "west_door", "from_space": "reception", "to_space": "west_gallery"},
            {"id": "east_door", "from_space": "reception", "to_space": "east_gallery"},
        ]
    else:
        raise ValueError(shape)
    return {
        "schema": "interior.design.brief.v1", "scope": "project",
        "design_domain": domain,
        "project": {
            "schema": general_design.SCHEMA,
            "intent": "Create an accessible, safe and useful arrangement for the named functions",
            "coordinate_basis": "concept",
            "spaces": spaces, "connections": links,
            "allow_empty_project": empty,
        },
    }


class GeneralDesignContract(unittest.TestCase):
    def test_arbitrary_purposes_and_2_room_cafe_or_workshop_are_verified(self):
        brief = program(domain="artist-led retail and studio")
        proposed = design.plan_design(brief)
        self.assertTrue(proposed["ok"], proposed)
        self.assertEqual(proposed["scope"], "project")
        self.assertEqual(proposed["plan_basis"], "agent_concept")
        self.assertEqual(proposed["plan"]["plan_scope"], "general")
        self.assertEqual(proposed["plan"]["extra_gates"], ["G8_circulation"])
        self.assertEqual(len(proposed["plan"]["spaces"]), 2)
        self.assertEqual(len(proposed["plan"]["openings"]), 2)
        self.assertEqual(proposed["semantic_purposes"]["workshop"],
                         "ceramics kiln and glazing production")
        self.assertTrue(all(x["pass"] for x in proposed["gates"]))
        self.assertEqual(len(proposed["gates"]), 8)
        self.assertEqual(set(proposed["limits"]["agent_proposed_opening_positions"]),
                         {"main_entry", "between_spaces"})
        compiled = validator.evaluate(proposed["plan"])
        output = scene.project(compiled, proposed["plan"])
        self.assertEqual({r["function"] for r in output["rooms"]},
                         {"handmade ceramics display and retail",
                          "ceramics kiln and glazing production"})
        self.assertEqual(len(output["walls"]), len(compiled["graph"]["walls"]))
        self.assertFalse(output["asset_gaps"])

    def test_u_shaped_building_keeps_actual_void_not_rectangle(self):
        b = program(shape="u_shaped", domain="exhibition_gallery")
        result = design.plan_design(b)
        self.assertTrue(result["ok"], result)
        self.assertTrue(all(x["pass"] for x in result["gates"]))
        spaces = result["plan"]["spaces"]
        self.assertEqual(len(spaces), 3)
        computed = validator.evaluate(result["plan"])["graph"]["rooms"]
        self.assertEqual({r["id"] for r in computed},
                         {"west_gallery", "reception", "east_gallery"})
        # U shape: a 300x300cm unbuilt central courtyard remains outside
        # the physical footprint; no fabricated fourth space fills it.
        from wholehome import geometry as g
        self.assertFalse(any(g.contains(
            [tuple(pt) for pt in r["boundary_cm"]], 450, 450) for r in computed))

    def test_exact_u_site_must_be_preserved_on_every_revision(self):
        b = program(shape="u_shaped", domain="open public exhibition")
        b["project"]["coordinate_basis"] = "user_measured"
        b["project"]["site_outline_cm"] = [
            [0, 0], [900, 0], [900, 600], [600, 600],
            [600, 300], [300, 300], [300, 600], [0, 600],
        ]
        planned = design.plan_design(b)
        self.assertTrue(planned["ok"], planned)
        self.assertEqual(planned["plan_basis"], "user_measured")
        self.assertTrue(planned["limits"]["site_outline_verified"])
        self.assertEqual(planned["gates"][-1]["id"], "G9_site_outline")
        self.assertTrue(planned["gates"][-1]["pass"])
        checked = validator.evaluate(planned["plan"])
        projected = scene.project(checked, planned["plan"])
        self.assertEqual(projected["plan_basis"], "user_measured")
        self.assertEqual(projected["site_outline_cm"],
                         b["project"]["site_outline_cm"])
        self.assertEqual(projected["design_scope"], "project")
        candidate, affected, _ = ops.apply(planned["plan"], checked, {
            "kind": "set_space_boundary", "space_id": "reception",
            "boundary_cm": [[300, 0], [600, 0], [600, 400], [300, 400]],
        })
        changed = validator.evaluate(candidate)
        self.assertFalse(changed["ok"])
        self.assertEqual(changed["failed_gates"], ["G9_site_outline"])
        with self.assertRaises(engine.CloudError) as ctx:
            ops.apply(planned["plan"], checked, {
                "kind": "replace_plan",
                "plan": {k:v for k,v in planned["plan"].items()
                         if k != "site_outline_cm"},
            })
        self.assertEqual(ctx.exception.code,
                         "SITE_OUTLINE_CHANGE_REQUIRES_CONFIRMATION")

    def test_explicit_invalid_site_is_not_replaced_by_bbox(self):
        b = program(shape="u_shaped")
        b["project"]["site_outline_cm"] = [
            [0, 0], [900, 0], [900, 600], [0, 600],
        ]
        # This is a rectangle that would incorrectly fill the 9m²
        # courtyard. It must not pass by dropping the supplied site.
        p = design.plan_design(b)
        self.assertFalse(p["ok"])
        self.assertEqual(p["failed_gates"], ["G9_site_outline"])
        b["project"]["site_outline_cm"] = [
            [0, 0], [900, 0], [900, 600], [600, 590], [0, 600],
        ]
        p = design.plan_design(b)
        self.assertFalse(p["ok"])
        self.assertEqual(p["status"], "unsupported")
        self.assertEqual(p["errors"][0]["code"], "NON_RECTILINEAR_SITE_UNSUPPORTED")

    def test_unverified_hard_constraints_block_project_creation(self):
        b = program()
        b["project"]["mandatory_unverified"] = [
            "Existing load-bearing column must remain at its measured position",
            "Certified public assembly fire egress",
        ]
        p = design.plan_design(b)
        self.assertFalse(p["ok"])
        self.assertEqual(p["errors"][0]["code"], "UNVERIFIABLE_MANDATORY_CONSTRAINT")
        with patch.object(design.project_store, "create_anonymous") as store:
            result = design.create_design(b)
        self.assertFalse(result["ok"])
        store.assert_not_called()

    def test_general_purpose_still_renders_actual_published_glb_furniture(self):
        # A café / workshop / studio must not need a corresponding V1
        # room_function enumeration to use the generic furniture compiler.
        proposal = {
            "schema": "interior.design.brief.v1", "scope": "project",
            "design_domain": "cafe / multi-purpose creative studio",
            "project": {
                "schema": general_design.SCHEMA,
                "intent": "An informal waiting room with sofa, chairs and tables",
                "coordinate_basis": "concept",
                "spaces": [{
                    "id": "creative_lounge",
                    "purpose": "informal cafe event lounge / recording studio",
                    "boundary_cm": [[0, 0], [620, 0], [620, 500], [0, 500]],
                    "furnish_request": "A cozy lounge with a sofa, coffee table and chair",
                }],
            },
        }
        result = design.plan_design(proposal)
        self.assertTrue(result["ok"], result.get("errors"))
        self.assertEqual(result["semantic_purposes"]["creative_lounge"],
                         "informal cafe event lounge / recording studio")
        validated = validator.evaluate(result["plan"])
        self.assertTrue(validated["ok"])
        items = scene.project(validated, result["plan"])["items"]
        self.assertGreaterEqual(len(items), 3)
        self.assertTrue(all(x["glb_url"].startswith("https://") and
                            x["asset_id"] for x in items))
        self.assertEqual({row["id"] for row in validated["graph"]["rooms"]},
                         {"creative_lounge"})

    def test_invalid_adjacency_not_turned_into_a_fake_door(self):
        b = program()
        b["project"]["spaces"][1]["boundary_cm"] = [
            [900, 0], [1200, 0], [1200, 450], [900, 450]]
        proposed = design.plan_design(b)
        self.assertFalse(proposed["ok"])
        self.assertTrue(proposed.get("errors"))
        self.assertNotIn("plan", proposed)

    def test_unknown_room_type_does_not_require_new_code(self):
        for semantic in ("Biofabrication wet lab", "茶艺展示区", "rehearsal booth"):
            with self.subTest(purpose=semantic):
                b = program(domain="any future user industry")
                b["project"]["spaces"][0]["purpose"] = semantic
                p = design.plan_design(b)
                self.assertTrue(p["ok"], p.get("errors"))
                self.assertEqual(p["semantic_purposes"]["gallery"], semantic)

    def test_measured_slanted_edge_is_not_silently_rectangularized(self):
        b = program()
        b["project"]["coordinate_basis"] = "user_measured"
        b["project"]["spaces"][0]["boundary_cm"][1] = [500, 25]
        p = design.plan_design(b)
        self.assertFalse(p["ok"])
        self.assertEqual(p["status"], "unsupported")
        self.assertEqual(p["errors"][0]["code"], "NON_RECTILINEAR_UNSUPPORTED")

    def test_bad_catalog_furniture_fails_closed(self):
        b = program(empty=False)
        b["project"]["spaces"][0]["published_items"] = [
            {"id": "fake", "family": "unpublished_fictional_family",
             "form": "invented", "place": {"wall": "wall_A", "along": 0.5}},
        ]
        result = design.plan_design(b)
        self.assertFalse(result["ok"])
        self.assertTrue(result.get("failed_gates") or result.get("errors"))

    def test_project_creation_uses_same_private_revision_store(self):
        p = design.plan_design(program())
        self.assertTrue(p["ok"], p)
        v = validator.evaluate(p["plan"])
        saved = {"plan": copy.deepcopy(p["plan"]), "result": v,
                 "project_id": "imp_" + "a" * 32, "revision": 1,
                 "expires_at": "2030-01-01"}
        with patch.object(design.project_store, "create_anonymous",
                          return_value=(saved, "private-key")) as store:
            created = design.create_design(
                program(), "Studio project",
                source_hash="trusted", network_hash="trusted-net")
        self.assertTrue(created["ok"])
        self.assertEqual(created["scope"], "project")
        self.assertEqual(created["project_key"], "private-key")
        self.assertEqual(store.call_args.args[0]["plan_scope"], "general")
        self.assertEqual(created["rooms"][0]["function"],
                         "handmade ceramics display and retail")
        with patch.object(design.project_store, "get", return_value=saved):
            result = design.get_scene(saved["project_id"], "private-key")
        self.assertEqual(result["design_scope"], "project")
        self.assertEqual(result["revision"], 1)
        self.assertEqual(len(result["rooms"]), 2)
        self.assertNotIn("private-key", str(result))

    def test_rejects_malformed_or_undefined_geometry(self):
        b = program()
        b["project"]["spaces"][0]["boundary_cm"] = []
        with self.assertRaises(ValidationError):
            design.UnifiedDesignBrief.model_validate(b)
        b2 = program()
        b2["project"]["connections"][1]["to_space"] = "ghost"
        with self.assertRaises(ValidationError):
            design.UnifiedDesignBrief.model_validate(b2)

if __name__ == "__main__":
    unittest.main()
