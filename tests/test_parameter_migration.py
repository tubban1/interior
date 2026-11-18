import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import onboard_model as om  # noqa: E402


def mutate(entry):
    name, spec = next((k, v) for k, v in sorted(entry["params"].items()) if v.get("type") == "number")
    spec["default"] = (spec["default"] + spec["maximum"]) / 2


class ParameterMigrationTests(unittest.TestCase):
    def setUp(self):
        self.source = json.loads(om.SOURCE.read_text(encoding="utf-8"))
        published = {(a["family"], a["form"]) for a in
                     json.loads((ROOT / "cloud/manifest.json").read_text(encoding="utf-8"))["assets"]}
        numeric = [x for x in self.source["forms"]
                   if any(v.get("type") == "number" and v["default"] < v["maximum"] for v in x["params"].values())]
        self.unpublished = next(x for x in numeric if (x["family"], x["form"]) not in published)
        self.published = next(x for x in numeric if (x["family"], x["form"]) in published)

    def changed(self, target):
        src = copy.deepcopy(self.source)
        new = next(x for x in src["forms"] if (x["family"], x["form"]) == (target["family"], target["form"]))
        mutate(new)
        return src, new

    def migration(self, old, new, **over):
        m = {"schema_version": 1, "id": "20261117-test", "reason": "Repair round changed an unpublished Form contract",
             "forms": [{"family": old["family"], "form": old["form"],
                        "old_sha256": om.digest(old), "new_sha256": om.digest(new)}]}
        m.update(over)
        return m

    def test_change_without_migration_is_refused(self):
        src, _ = self.changed(self.unpublished)
        with self.assertRaisesRegex(om.OnboardError, "separate migration required"):
            om.sync_source(src)

    def test_unpublished_change_with_exact_migration_passes_dry_run(self):
        src, new = self.changed(self.unpublished)
        r = om.sync_source(src, migration=self.migration(self.unpublished, new))
        self.assertEqual(r["status"], "sync_dry_run")
        self.assertEqual(r["migrated_unpublished_forms"],
                         [{"family": new["family"], "form": new["form"]}])
        self.assertEqual(r["existing_forms_preserved"], len(self.source["forms"]) - 1)

    def test_published_form_is_immutable(self):
        src, new = self.changed(self.published)
        with self.assertRaisesRegex(om.OnboardError, "Published Form contract is immutable"):
            om.sync_source(src, migration=self.migration(self.published, new))

    def test_digest_and_coverage_must_be_exact(self):
        src, new = self.changed(self.unpublished)
        bad = self.migration(self.unpublished, new)
        bad["forms"][0]["new_sha256"] = "0" * 64
        with self.assertRaisesRegex(om.OnboardError, "digest mismatch"):
            om.sync_source(src, migration=bad)
        extra = self.migration(self.unpublished, new)
        extra["forms"].append({"family": self.published["family"], "form": self.published["form"],
                               "old_sha256": "0" * 64, "new_sha256": "0" * 64})
        with self.assertRaisesRegex(om.OnboardError, "exactly the changed Forms"):
            om.sync_source(src, migration=extra)

    def test_migration_without_change_and_removal_are_refused(self):
        with self.assertRaisesRegex(om.OnboardError, "no existing Form changed"):
            om.sync_source(copy.deepcopy(self.source),
                           migration=self.migration(self.unpublished, self.unpublished))
        src = copy.deepcopy(self.source)
        gone = src["forms"].pop()
        src["count"] -= 1
        src["native_param_count"] -= len(gone["params"])
        with self.assertRaisesRegex(om.OnboardError, "deleted/changed"):
            om.sync_source(src, migration=self.migration(self.unpublished, self.unpublished))

    def test_apply_still_requires_real_blender(self):
        src, new = self.changed(self.unpublished)
        with self.assertRaisesRegex(om.OnboardError, "fresh Blender execution"):
            om.sync_source(src, apply=True, migration=self.migration(self.unpublished, new))


if __name__ == "__main__":
    unittest.main()
