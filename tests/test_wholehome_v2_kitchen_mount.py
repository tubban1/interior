"""V2 must never misrepresent an unverified kitchen installation as a real one."""
from __future__ import annotations

import copy
import pathlib
import sys
import unittest

ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
from wholehome import fixtures

class KitchenHostContract(unittest.TestCase):
    def test_current_published_sink_and_cooktop_have_no_verified_host(self):
        host=fixtures._asset(("kitchen_base","door"))
        sink=fixtures._asset(("kitchen_sink","single_bowl"))
        cook=fixtures._asset(("cooktop","electric"))
        self.assertFalse(fixtures._verified_kitchen_station(host,sink,"sink"))
        self.assertFalse(fixtures._verified_kitchen_station(host,cook,"cooking"))

    def test_cooktop_width_exceeds_current_sixty_centimetre_host(self):
        host=copy.deepcopy(fixtures._asset(("kitchen_base","door")))
        guest=fixtures._asset(("cooktop","electric"))
        host["metadata"]["support_surfaces"]=[{"name":"worktop","kind":"worktop",
            "size_cm":[60,60],"surface_height_cm":87,"installation_verified":True}]
        self.assertFalse(fixtures._verified_kitchen_station(host,guest,"cooking"))
        host["bbox"]["size"]=[65,65,87]
        host["metadata"]["support_surfaces"][0]["size_cm"]=[65,62]
        self.assertTrue(fixtures._verified_kitchen_station(host,guest,"cooking"))

    def test_sink_requires_measured_cutout_and_reviewed_surface(self):
        host=copy.deepcopy(fixtures._asset(("kitchen_base","door")))
        sink=fixtures._asset(("kitchen_sink","single_bowl"))
        surface={"name":"worktop","kind":"worktop","size_cm":[60,60],
                 "surface_height_cm":87}
        host["metadata"]["support_surfaces"]=[surface]
        self.assertFalse(fixtures._verified_kitchen_station(host,sink,"sink"))
        surface["installation_verified"]=True
        self.assertFalse(fixtures._verified_kitchen_station(host,sink,"sink"))
        surface["cutout_cm"]=[58,48]
        self.assertTrue(fixtures._verified_kitchen_station(host,sink,"sink"))
        surface["cutout_cm"]=[40,30]
        self.assertFalse(fixtures._verified_kitchen_station(host,sink,"sink"))


if __name__=="__main__":unittest.main()
