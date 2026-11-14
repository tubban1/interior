"""Release facts for the first two fully signed Interior GLB assets.

No model bytes in Git; signed admission proof and immutable CDN SHA are
checked against the catalog and runtime compiler.
"""
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
sys.path.insert(0,str(ROOT/"tools/component_factory"))
import engine
import agent_service
from production_release_guard import verify_cloud_manifest

SOURCES={
 ("headboard","freestanding"):"72a44161caf3280610f01727ddd277a7d5794276864aeed29af08ffd6951e201",
 ("bar_table","rect"):"3b486cc9e44505b84592be3ee26fa28ab6de0c1e66dca7c29b1cf1a732d6683e"
}
class TwoSignedAssets(unittest.TestCase):
    def test_catalog_preserves_exact_two_original_signed_sha(self):
        manifest=engine.MANIFEST
        published=[a for a in manifest["assets"] if a.get("reviewed") is True and a.get("public_url")]
        self.assertEqual(len(published),manifest["asset_count"])
        self.assertGreaterEqual(manifest["asset_count"],105)
        self.assertGreaterEqual(engine.CATALOG["count"],132)
        self.assertEqual(manifest["catalog_forms"],engine.CATALOG["count"])
        originals=[x for x in published if (x["family"],x["form"]) in SOURCES]
        self.assertEqual(len(originals),len(SOURCES))
        for entry in originals:
            key=entry["family"],entry["form"]
            self.assertIn(key,SOURCES)
            self.assertEqual(entry["glb_sha256"],SOURCES[key])
            self.assertEqual(entry["public_url"].split("/")[-1],SOURCES[key]+".glb")
            selected=engine.find_asset(*key,{})
            self.assertEqual(selected["id"],entry["id"])
            self.assertEqual(selected["glb_sha256"],SOURCES[key])
            schema=engine.ENTRIES[key]["params"]
            for pname,value in entry["params"].items():
                self.assertEqual(schema[pname]["default"],value)
                if isinstance(value,(int,float)) and type(value)!=bool:
                    self.assertEqual(schema[pname]["minimum"],value)
                    self.assertEqual(schema[pname]["maximum"],value)
        self.assertEqual(agent_service.capabilities()["catalog"]["published_approved_assets"],len(published))

    def test_all_current_signed_assets_are_runtime_selectable(self):
        approved=[a for a in engine.MANIFEST["assets"] if a.get("reviewed") is True and a.get("public_url")]
        self.assertEqual(len(approved),engine.MANIFEST["asset_count"])
        self.assertEqual(len({(a["family"],a["form"]) for a in approved}),len(approved))
        # P0 no longer transmits all Form names in a startup response.
        # The authoritative manifest remains exact and small discovery
        # requests expose individual Family/Form publication state.
        from catalog_discovery import family as family_discover
        for a in approved:
            visible=family_discover(a["family"])["forms"]
            self.assertTrue(any(f["form"]==a["form"] and f["state"]=="published"
                                for f in visible),a["family"]+"/"+a["form"])
        # This additionally detects hidden conflicts between old unapproved
        # GLB tiers and the exact newly approved default parameter selection.
        for asset in approved:
            selected=engine.find_asset(asset["family"],asset["form"],{})
            self.assertEqual(selected["glb_sha256"],asset["glb_sha256"])
            self.assertEqual(selected["params"],asset["params"])
            self.assertTrue(selected["public_url"].startswith("https://"))

    def test_published_forms_are_selectable_from_natural_language(self):
        self.assertEqual(agent_service._requested_asset_forms("Add a bar table"),
                         (("bar_table","rect"),))
        self.assertEqual(agent_service._requested_asset_forms("加一个床头板"),
                         (("headboard","freestanding"),))
        self.assertEqual(agent_service._requested_asset_forms("摆放吧台桌"),
                         (("bar_table","rect"),))

    def test_seven_gates_have_committed_pinned_proofs(self):
        result=verify_cloud_manifest(ROOT/"cloud/manifest.json",root=ROOT)
        self.assertEqual(result["published_with_pinned_admission"],engine.MANIFEST["asset_count"])
        self.assertTrue(all(a["proofs"]>=7 for a in result["receipts_checked"]))

    def test_real_furnishing_compiles_with_verified_glb_url(self):
        space=json.loads((ROOT/"cases/spaces/04_narrow_dining.json").read_text())
        for (family,form),sha in SOURCES.items():
            item={"id":"test_"+family,"family":family,"form":form,
                  "params":{},"place":{"zone":"zone_01","at":"center"}}
            result=agent_service.prepare_design("An explicitly furnished measured room",
                  "new_design",space,[item])
            self.assertEqual(result["status"],"ready",result.get("errors"))
            compiled=result["compiled"]
            self.assertTrue(compiled["validation"]["ok"])
            self.assertEqual(compiled["solution"]["items"][0]["glb_url"].split("/")[-1],
                             sha+".glb")

    def test_historical_form_without_published_glb_is_still_blocked(self):
        self.assertTrue(all(a.get("reviewed") is True for a in engine.MANIFEST["assets"]))
        missing=next((x["family"],x["form"]) for x in engine.CATALOG["items"]
                     if (x["family"],x["form"]) not in engine.TIERS)
        with self.assertRaises(engine.CloudError) as error:
            engine.find_asset(*missing,{})
        self.assertEqual(error.exception.code,"PARAM_TIER_UNAVAILABLE")
if __name__=="__main__":unittest.main()
