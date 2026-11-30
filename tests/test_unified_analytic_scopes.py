"""Measured and concept single-floor analytic projects share real geometry and persistence."""
import copy
import math
import unittest
from tests.test_unified_house_scene import ellipse, rectangle, SITE, CURVE
from wholehome.curved_geometry import CurveError
from wholehome import project_store
import unified_design as u


def line(a,b):return dict(kind='line',start_cm=a,end_cm=b)
def arc(start,sweep,r):return dict(kind='circle_arc',center_cm=[0,0],radius_cm=r,start_deg=start,sweep_deg=sweep)
def boundary(parts):return dict(schema=CURVE,coordinate_basis='concept',segments=parts)
def space(id,purpose,b):return dict(id=id,purpose=purpose,category='indoor',boundary=b)
def site(scope='room',kind='elliptical'):
    if kind=='elliptical':
        shell=ellipse(rx=600,ry=600000/(600*math.pi),basis='concept')
        if scope=='room':spaces=[space('studio','study',shell)]
        else:
            ry=shell['segments'][0]['radius_y_cm']; a=shell['segments'][0]
            spaces=[space('living','living',boundary([{**a,'start_deg':0,'sweep_deg':180},line([-600,0],[600,0])])),space('sleep','bedroom',boundary([{**a,'start_deg':180,'sweep_deg':180},line([600,0],[-600,0])]))]
    else:
        r=math.sqrt(1200000/math.pi)
        shell=boundary([arc(0,180,r),line([-r,0],[r,0])]);spaces=[space('living','living',shell)]
    return dict(schema=SITE,jurisdiction={'country':None},required_features=['curved','room_topology'],storeys=[dict(id='ground',elevation_cm=0,clear_height_cm=270,envelope=shell,room_layout={'spaces':spaces})],vertical_connections=[])

def brief(scope='room',kind='elliptical'):
    return dict(schema='interior.design.brief.v1',scope=scope,required_outline_kind=kind,analytic_site=site(scope,kind))

class AnalyticScopes(unittest.TestCase):
    def test_elliptical_room_and_home_and_semicircular_room(self):
        for scope,kind in [('room','elliptical'),('home','elliptical'),('room','semicircular')]:
            with self.subTest(scope=scope,kind=kind):
                result=u.plan_design(brief(scope,kind))
                self.assertEqual(result['scope'],scope);self.assertEqual(result['plan_basis'],'agent_concept');self.assertAlmostEqual(result['totals']['floor_area_m2'],60,places=3)
                self.assertTrue(result['levels'][0]['mesh']['outer_walls']['triangles']);self.assertFalse(result['full_3d_complete'])
    def test_scope_cannot_be_silently_substituted(self):
        b=brief('room');b['analytic_site']=site('home')
        with self.assertRaises(CurveError):u.plan_design(b)
        b=brief('home');b['analytic_site']=site('room')
        with self.assertRaises(CurveError):u.plan_design(b)
        b=brief();b['required_outline_kind']='semicircular'
        with self.assertRaises(CurveError):u.plan_design(b)
    def test_real_asset_and_door_on_ellipse(self):
        b=brief('home');base=u.plan_design(b);l=base['levels'][0];wall=l['mesh']['partitions'][0]
        floor=b['analytic_site']['storeys'][0];floor['room_layout']['partition_openings']=[dict(id='door',wall_id=wall['id'],kind='door',offset_cm=400,width_cm=100,height_cm=210,sill_cm=0)]
        floor['furniture']=[dict(id='chair',room_id='living',asset_id='chair_dining_wood_4f2593547e25098c',position_cm=[0,160],rotation_deg=0)]
        out=u.plan_design(b);self.assertEqual(out['levels'][0]['mesh']['partitions'][0]['mesh']['opening_count'],1);self.assertTrue(out['levels'][0]['furniture'][0]['glb_url'].endswith('.glb'))
    def test_store_rejects_edited_scope_violation(self):
        b=brief('room');p={'schema':'interior.house.plan.v1','plan_scope':'room','site':b['analytic_site'],'required_outline_kind':b['required_outline_kind']}
        self.assertEqual(project_store._evaluate_ok(p)['scope'],'room');p['site']=site('home')
        with self.assertRaises(project_store.CloudError):project_store._evaluate_ok(p)
