import copy
import unittest
from tests.test_house_floor_room_topology import building, rectangle
from tests.test_unified_house_scene import ellipse
from wholehome.house_scene import build
from wholehome.realworld_profile import audit
from wholehome.curved_geometry import CurveError
from wholehome.house_ops import apply, level_digests
from wholehome.input_contract import UnifiedOperation
from pydantic import TypeAdapter


def opening(id='entrance', **overrides):
    return dict(id=id,segment_index=0,kind='door',offset_cm=100,width_cm=100,height_cm=210,sill_cm=0,**{}) | overrides

class FacadeClearance(unittest.TestCase):
    def test_real_facade_hole_and_window(self):
        site=building();level=site['storeys'][0]
        level['facade_openings']=[opening(),opening('window',offset_cm=650,kind='window',sill_cm=90,height_cm=120)]
        scene=build(site); ground=scene['levels'][0];mesh=ground['mesh']['outer_walls']
        self.assertEqual(mesh['opening_count'],2)
        spans=mesh['spans']; self.assertTrue(all(x['solid_bands_cm']==[(210,270)] for x in spans if x['opening_id']=='entrance'))
        self.assertTrue(all(x['solid_bands_cm']==[(0,90),(210,270)] for x in spans if x['opening_id']=='window'))
        self.assertIn('facade_openings',scene['features'])
        self.assertFalse(ground['clearance_audit']['egress_verified'])
        self.assertFalse(ground['clearance_audit']['all_rooms_connected_to_facade_passage'])
        self.assertFalse(scene['full_3d_complete'])
    def test_connected_room_clearance_requires_actual_openings(self):
        site=building();level=site['storeys'][0];level['facade_openings']=[opening()]
        before=build(site)['levels'][0]
        self.assertEqual(before['clearance_audit']['component_count'],3)
        level['room_layout']['partition_openings']=[dict(id='p'+str(i),wall_id=w['id'],kind='door',offset_cm=120,width_cm=100,height_cm=210,sill_cm=0) for i,w in enumerate(before['mesh']['partitions'])]
        after=build(site)['levels'][0]['clearance_audit']
        self.assertEqual(after['component_count'],1)
        self.assertTrue(after['all_rooms_connected_to_facade_passage'])
        self.assertFalse(after['egress_verified'])
    def test_ellipse_opening_remains_analytic(self):
        site=building();site['storeys']=[dict(id='ground',elevation_cm=0,clear_height_cm=270,envelope=ellipse(),facade_openings=[opening()])];site['vertical_connections']=[];site['required_features']=['facade_openings','curved']
        scene=build(site,required_outline_kind='elliptical');l=scene['levels'][0]
        self.assertEqual(l['shape']['family'],'ellipse')
        self.assertEqual(l['mesh']['outer_walls']['opening_count'],1)
        self.assertGreater(len(l['facade_openings'][0]['outline_cm']),2)
    def test_bad_facade_fails_even_without_mesh_request(self):
        for patch in ({'segment_index':9},{'offset_cm':0},{'offset_cm':960},{'width_cm':50},{'height_cm':280},{'sill_cm':10}):
            with self.subTest(patch=patch):
                site=building();site['storeys'][0]['facade_openings']=[opening(**patch)]
                with self.assertRaises(CurveError):audit(site)
    def test_collision_and_overlap(self):
        site=building();site['storeys'][0]['facade_openings']=[opening(offset_cm=450)]
        with self.assertRaises(CurveError) as err:audit(site)
        self.assertEqual(err.exception.code,'HOUSE_FACADE_BLOCKED')
        site=building();site['storeys'][0]['facade_openings']=[opening(),opening('other',offset_cm=150)]
        with self.assertRaises(CurveError):audit(site)
    def test_typed_scoped_edit(self):
        site=building();plan=dict(schema='interior.house.plan.v1',plan_scope='house',site=site)
        op=TypeAdapter(UnifiedOperation).validate_python(dict(kind='house_set_facade_openings',level_id='ground',facade_openings=[opening()],confirm_geometry_change=True)).model_dump()
        new,affected,_=apply(plan,op)
        self.assertEqual(affected,{'ground'});self.assertEqual(level_digests(new)['upper'],level_digests(plan)['upper'])
        self.assertEqual(build(new['site'])['levels'][0]['mesh']['outer_walls']['opening_count'],1)
