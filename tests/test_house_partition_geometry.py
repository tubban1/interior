import copy
import unittest
from tests.test_house_floor_room_topology import building, rectangle
from wholehome.house_scene import build
from wholehome.realworld_profile import audit
from wholehome.curved_geometry import CurveError
from wholehome.house_ops import apply, level_digests
from wholehome.input_contract import UnifiedOperation
from pydantic import TypeAdapter


def door_site():
    site=building()
    scene=build(site)
    w=next(w for w in scene['levels'][0]['mesh']['partitions'] if w['rooms']==['left','lower'])
    site['storeys'][0]['room_layout']['partition_openings']=[dict(id='door_one',wall_id=w['id'],kind='door',offset_cm=100,width_cm=90,height_cm=210,sill_cm=0)]
    return site,w['id']

class Partitions(unittest.TestCase):
    def test_physical_opening_and_real_level_coordinates(self):
        site,wid=door_site(); result=build(site)
        level=result['levels'][0]; wall=next(w for w in level['mesh']['partitions'] if w['id']==wid)
        self.assertEqual(wall['mesh']['opening_count'],1)
        gap=[s for s in wall['mesh']['spans'] if s['opening_id']=='door_one']
        self.assertTrue(gap)
        self.assertTrue(all(s['solid_bands_cm']==[(210,270)] for s in gap))
        self.assertAlmostEqual(sum(s['end_cm']-s['start_cm'] for s in gap),90)
        self.assertEqual(level['room_graph']['interior_passages'][0]['between'],['left','lower'])
        self.assertFalse(level['room_graph']['egress_verified'])
        self.assertTrue(all(300<=v[2]<=570 for w in result['levels'][1]['mesh']['partitions'] for v in w['mesh']['vertices_cm']))
        self.assertFalse(result['full_3d_complete'])
    def test_opening_direction_independent_of_room_order(self):
        site,wid=door_site(); before=build(site)
        site['storeys'][0]['room_layout']['spaces'].reverse(); after=build(site)
        def wall(s): return next(w for w in s['levels'][0]['mesh']['partitions'] if w['id']==wid)
        self.assertEqual(wall(before)['solid_spans_cm'],wall(after)['solid_spans_cm'])
    def test_bad_opening_fails_before_save(self):
        for patch in ({'offset_cm':0},{'width_cm':50},{'height_cm':280},{'wall_id':'not_real'},{'sill_cm':10}):
            with self.subTest(patch=patch):
                site,_=door_site();site['storeys'][0]['room_layout']['partition_openings'][0].update(patch)
                with self.assertRaises(CurveError): audit(site)
    def test_thick_partition_hits_column_even_if_centerline_does_not(self):
        site=building();site['storeys'][0]['fixed_obstacles'][0]['boundary']=rectangle(451,600,40,40)
        with self.assertRaises(CurveError) as error: audit(site)
        self.assertEqual(error.exception.code,'HOUSE_PARTITION_STRUCTURE_COLLISION')
    def test_typed_layout_edit_scoped_and_revalidated(self):
        site,wid=door_site();old=building()
        plan={'schema':'interior.house.plan.v1','plan_scope':'house','site':old}
        raw={'kind':'house_set_room_layout','level_id':'ground','room_layout':site['storeys'][0]['room_layout'],'confirm_geometry_change':True}
        op=TypeAdapter(UnifiedOperation).validate_python(raw).model_dump()
        new,affected,_=apply(plan,op)
        self.assertEqual(affected,{'ground'})
        self.assertEqual(level_digests(plan)['upper'],level_digests(new)['upper'])
        self.assertEqual(build(new['site'])['levels'][0]['room_graph']['interior_passages'][0]['id'],'door_one')
        self.assertEqual(plan['site'],old)
    def test_overlapping_openings_rejected(self):
        site,_=door_site(); ops=site['storeys'][0]['room_layout']['partition_openings'];other=copy.deepcopy(ops[0]);other['id']='door_two';other['offset_cm']=130;ops.append(other)
        with self.assertRaises(CurveError):audit(site)

    def test_analytic_curved_shared_partition_with_actual_opening(self):
        from wholehome.curved_geometry import SCHEMA
        def line(a,b): return {'kind':'line','start_cm':a,'end_cm':b}
        def arc(start,sweep): return {'kind':'circle_arc','center_cm':[500,400],'radius_cm':400,'start_deg':start,'sweep_deg':sweep}
        def b(parts): return {'schema':SCHEMA,'coordinate_basis':'concept','segments':parts}
        site=building(); site['storeys']=site['storeys'][:1];site['vertical_connections']=[];site['required_features']=['partition_geometry']
        level=site['storeys'][0];level['fixed_obstacles']=[]
        level['room_layout']['spaces']=[
            {'id':'left','purpose':'living','category':'indoor','boundary':b([line([0,0],[500,0]),arc(-90,180),line([500,800],[0,800]),line([0,800],[0,0])])},
            {'id':'right','purpose':'studio','category':'indoor','boundary':b([line([500,0],[1000,0]),line([1000,0],[1000,800]),line([1000,800],[500,800]),arc(90,-180)])}]
        base=build(site);w=base['levels'][0]['mesh']['partitions'][0]
        self.assertAlmostEqual(w['length_cm'],400*3.141592653589793,places=4)
        level['room_layout']['partition_openings']=[dict(id='curve_door',wall_id=w['id'],kind='door',offset_cm=450,width_cm=100,height_cm=210,sill_cm=0)]
        after=build(site);p=after['levels'][0]['mesh']['partitions'][0]
        self.assertEqual(p['mesh']['opening_count'],1)
        self.assertGreater(len(p['mesh']['triangles']),300)
        self.assertEqual(after['levels'][0]['room_graph']['interior_passages'][0]['id'],'curve_door')
