"""M2 phase 1: identical fingerprints across PYTHONHASHSEED values and repeat runs."""
from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cloud"))

from wholehome import floorplan  # noqa: E402

BRIEF = ROOT / "cloud" / "wholehome" / "examples" / "brief_200_4b2l2b.v0.json"
SUMMARY = ROOT / "docs" / "wholehome" / "m2" / "m2_200_4b2l2b.summary.json"


class Determinism(unittest.TestCase):
    def test_hash_seeds_give_identical_fingerprint(self):
        prints = {}
        for seed in ("0", "1", "4242"):
            out = subprocess.run([sys.executable, str(ROOT / "cloud" / "wholehome" / "run_m2.py"), str(BRIEF),
                                  "--print-fingerprint"], capture_output=True, text=True,
                                 env=dict(os.environ, PYTHONHASHSEED=seed), check=True)
            prints[seed] = out.stdout.strip()
        self.assertEqual(len(set(prints.values())), 1, prints)
        committed = json.loads(SUMMARY.read_text(encoding="utf-8"))
        self.assertEqual(prints["0"], committed["fingerprint"])
        self.assertEqual(committed["determinism"]["pythonhashseed_fingerprints"],
                         {s: prints["0"] for s in ("0", "1", "4242")})

    def test_repeat_in_process_is_identical(self):
        brief = json.loads(BRIEF.read_text(encoding="utf-8"))
        a = floorplan.generate(brief)
        b = floorplan.generate(json.loads(json.dumps(brief)))
        self.assertEqual(a["fingerprint"], b["fingerprint"])
        self.assertEqual(floorplan.validator.canonical(a), floorplan.validator.canonical(b))


if __name__ == "__main__":
    unittest.main()
