"""Full-home semantic ontology, 1208 form resolution and specialized material/geometry guards."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]

def script(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/"tools"/(name+".py"))
    obj=importlib.util.module_from_spec(spec);spec.loader.exec_module(obj)
    return obj

house=script("household_param_system")
item=script("parametric_contract")


class WholeHomeExtendedContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ext=house.load("parametric_extensions.v1.json")
        cls.ont=house.load("home_parameter_ontology.v1.json")

    def test_all_1208_shapes_have_typed_inheritance_and_nine_new_materials(self):
        result=house.detailed_contract_validate()
        self.assertEqual(result["typed_physical_semantics"],173)
        self.assertEqual(result["geometry_operation_definitions"],16)
        self.assertEqual(result["material_family_definitions"],23)
        self.assertEqual(result["candidate_geometry_forms"],1208)
        self.assertEqual(result["specialized_geometry_schema_only"],7)
        self.assertEqual(result["specialized_material_schema_only"],9)
        self.assertEqual(result["real_threejs_parameterized"],0)
        self.assertTrue(result["all_forms_have_inherited_typed_contract"])

    def test_indoors_existing_source_ranges_vs_future_form(self):
        sofa=house.resolve_form("sofa","two_seat")
        self.assertEqual(sofa["category"],"seating")
        self.assertEqual(sofa["source_blender_parameters"]["width"]["minimum"],150)
        self.assertTrue(sofa["source_numeric_bounds_complete"])
        self.assertFalse(sofa["threejs_live_geometry_verified"])
        proposed=house.resolve_form("ottoman","round")
        self.assertIsNone(proposed["source_blender_parameters"])
        self.assertFalse(proposed["source_numeric_bounds_complete"])
        self.assertEqual(proposed["inherited_parameters"]["width_cm"]["unit"],"cm")

    def test_outdoor_special_geometries_appear_in_resolved_contract(self):
        self.assertIn("terrain_heightfield",{x["id"] for x in house.resolve_form("decking","plank")["geometry_operations"]})
        self.assertIn("water_surface",{x["id"] for x in house.resolve_form("pond","lined")["geometry_operations"]})
        self.assertIn("fabric_tension",{x["id"] for x in house.resolve_form("shade_sail","triangular")["geometry_operations"]})
        solar=house.resolve_form("solar_panel","roof")
        self.assertIn("photovoltaic",{x["id"] for x in solar["material_families"]})
        self.assertIn("water_liquid",{x["id"] for x in house.resolve_form("pond","lined")["material_families"]})

    def test_type_validation_and_source_range_fail_closed(self):
        valid=house.check_configuration({"family":"sofa","form":"two_seat","dimensions":{"width_cm":180}},stage="build")
        self.assertTrue(valid["valid"])
        self.assertFalse(valid["can_render_in_threejs"])
        for case in [
            {"family":"sofa","form":"two_seat","dimensions":{"width_cm":300}},
            {"family":"sofa","form":"two_seat","dimensions":{"width_cm":"180"}},
            {"family":"sofa","form":"two_seat","dimensions":{"width_cm":float("nan")}},
            {"family":"sofa","form":"two_seat","dimensions":{"width_cm":True}},
            {"family":"sofa","form":"two_seat","dimensions":{"made_up_width":180}},
            {"family":"sofa","form":"two_seat","environment":"pool"},
        ]:
            with self.subTest(case=case),self.assertRaises(house.IncompleteContract):
                house.check_configuration(case,stage="design" if "environment" in case or "made_up_width" in case.get("dimensions",{}) else "build")
        with self.assertRaises(house.IncompleteContract):
            house.check_configuration({"family":"ottoman","form":"round","dimensions":{"width_cm":60}},stage="build")
        with self.assertRaises(house.IncompleteContract):
            house.check_configuration({"family":"sofa","form":"two_seat","dimensions":{"width_cm":180}},stage="browser")

    def test_extensions_material_palette_and_texture_guards(self):
        base={"family":"solar_panel","form":"roof","environment":"roof_terrace","materials":{
            "pv_cells":{"material_family":"photovoltaic","material_type":"monocrystalline",
              "colorway":{"mode":"pattern","colors":["#253849","#445566"]},
              "pattern":{"pattern_type":"cell_grid","repeat_cm":15},"texture_basis":"local_cm"}
        }}
        slots=house.resolve_form("solar_panel","roof")["material_slots"]
        # Family surface slot names are design-proposed and must be exactly matched.
        self.assertIn("pv_cells",slots)
        self.assertTrue(house.check_configuration(base)["valid"])
        fake=json.loads(json.dumps(base));fake["materials"]["pv_cells"]["pattern"]["repeat_cm"]=0
        with self.assertRaises(house.IncompleteContract):
            house.check_configuration(fake)
        fake=json.loads(json.dumps(base));fake["materials"]["pv_cells"]["material_family"]="water_liquid"
        with self.assertRaises(house.IncompleteContract):
            house.check_configuration(fake)
        bad=json.loads(json.dumps(base));bad["materials"]["pv_cells"]["colorway"]["mode"]="heather"
        with self.assertRaises(house.IncompleteContract):
            house.check_configuration(bad)

    def test_specialized_operation_template_payload_is_structurally_checked(self):
        template={"schema_version":1,"category":"outdoor_garden","subcategory":"outdoor_groundworks",
                  "family":"decking","form":"plank","authoring_status":"draft",
                  "dimensions":{"reference_cm":{"width":300,"depth":250,"height":5},
                                "parametric_keys":["width_cm"],"measured_geometry_required":True},
                  "parts":[{"part_id":"tile_surface","material_slot":"finish","anchor":"ground_surface",
                            "geometry_operation":"surface_tiling",
                            "operation_parameters":{"host_surface_id":"ground_1","tile_width_cm":30,
                              "tile_length_cm":60,"joint_width_cm":0.4,"layout":"grid","rotation_deg":0}}],
                  "material_slots":{"finish":{"material_family":"stone","material_type":"travertine",
                      "colorway":{"mode":"solid","colors":["#C9B9A0"]},
                      "texture_basis":"local_cm"}},
                  "spatial_constraints":{"mount":"floor","clearance_profile":"site_paving",
                      "requires_solver_validation":True}}
        self.assertTrue(item.validate_template(template)["valid"])
        invalid=json.loads(json.dumps(template))
        invalid["parts"][0]["operation_parameters"]["tile_width_cm"]=-20
        with self.assertRaises(item.ContractError):
            item.validate_template(invalid)
        invalid=json.loads(json.dumps(template))
        invalid["parts"][0].pop("operation_parameters")
        with self.assertRaises(item.ContractError):
            item.validate_template(invalid)
        invalid=json.loads(json.dumps(template))
        invalid["subcategory"]="outdoor_shade"
        with self.assertRaises(item.ContractError):
            item.validate_template(invalid)

    def test_all_seven_json_payload_shapes_validate(self):
        import jsonschema
        samples={
            "spline_extrusion":{"path_points_cm":[[0,0,0],[100,0,0]],"profile_cross_section_cm":[[0,0],[1,0],[0,1]],"closed_path":False,"corner_mode":"round","min_bend_radius_cm":3},
            "cutout_boolean":{"host_surface_id":"wall_north","cutouts":[{"origin_xy_cm":[50,100],"size_xy_cm":[100,120],"depth_cm":20}],"clearance_cm":10,"penetration_depth_cm":20},
            "surface_tiling":{"host_surface_id":"floor","tile_width_cm":30,"tile_length_cm":60,"joint_width_cm":0.4,"layout":"grid","rotation_deg":0},
            "terrain_heightfield":{"area_polygon_cm":[[0,0],[100,0],[100,100]],"elevation_grid_cm":[[1,2],[2,1]],"cell_spacing_cm":50,"boundary_interpolation":"linear"},
            "scatter_instances":{"host_surface_id":"lawn","distribution_area_polygon_cm":[[0,0],[100,0],[0,100]],"density_per_m2":20,"distribution":"poisson","seed":4,"minimum_separation_cm":5},
            "fabric_tension":{"anchors_cm":[[0,0,200],[100,0,210],[0,100,195]],"surface_type":"triangular","fabric_thickness_mm":2,"sag_ratio":0.05,"deployment_state":"deployed","wind_environment":"sheltered"},
            "water_surface":{"basin_id":"pond_one","water_level_cm":30,"boundary_polygon_cm":[[0,0],[100,0],[0,100]],"optical_type":"clear","wave_amplitude_cm":1}
        }
        self.assertEqual(set(samples),set(self.ext["geom_extensions"]))
        for name,sample in samples.items():
            with self.subTest(op=name):
                jsonschema.validate(sample,self.ext["geom_extensions"][name]["input_json_schema"])

if __name__=="__main__":unittest.main()
