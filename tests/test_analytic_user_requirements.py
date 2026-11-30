"""Semantic requirements and a non-rectangular five-room dwelling.

This authored fixture is a concept, not surveyed geometry. Parameterized
arcs and chords exercise the same generic geometry solver as other sites.
"""
import copy
import math
import unittest
from unittest.mock import patch
from tests.test_unified_analytic_scopes import arc,boundary,line,space,brief
from tests.test_unified_house_scene import SITE
from wholehome.curved_geometry import CurveError
from wholehome import project_store,house_ops
import unified_design as u


def curved_dwelling(area=60):
    r=math.sqrt(area*20000/math.pi)
    y=130
    limit=math.sqrt(r*r-y*y)
    a=math.degrees(math.asin(y/r))
    shell=boundary([arc(0,180,r),line([-r,0],[r,0])])
    corridor=boundary([line([-r,0],[r,0]),arc(0,a,r),line([limit,y],[-limit,y]),arc(180-a,a,r)])
    cuts=[-limit,-.40*r,.04*r,.46*r,limit]
    spaces=[space('entry','entry',corridor)]
    for i,purpose in enumerate(['living','bedroom','kitchen','bathroom']):
        x0,x1=cuts[i:i+2]
        z0=math.sqrt(max(0,r*r-x0*x0));z1=math.sqrt(max(0,r*r-x1*x1))
        t0=math.degrees(math.acos(x1/r));t1=math.degrees(math.acos(x0/r))
        segs=[line([x0,y],[x1,y])]
        if z1-y>1e-5:segs.append(line([x1,y],[x1,z1]))
        segs.append(arc(t0,t1-t0,r))
        if z0-y>1e-5:segs.append(line([x0,z0],[x0,y]))
        spaces.append(space(purpose,purpose,boundary(segs)))
    floor=dict(id='ground',elevation_cm=0,clear_height_cm=270,envelope=shell,room_layout={'spaces':spaces})
    s=dict(schema=SITE,jurisdiction={'country':None},required_features=['curved','room_topology'],storeys=[floor],vertical_connections=[])
    b=dict(schema='interior.design.brief.v1',scope='home',required_outline_kind='semicircular',analytic_site=s)
    base=u.plan_design(b)['levels'][0]
    floor['room_layout']['partition_openings']=[dict(id='door_'+str(i),wall_id=w['id'],kind='door',offset_cm=(w['length_cm']-90)/2,width_cm=90,height_cm=210,sill_cm=0) for i,w in enumerate(base['mesh']['partitions']) if 'entry' in w['rooms']]
    floor['facade_openings']=[dict(id='entrance',segment_index=1,kind='door',offset_cm=r-50,width_cm=100,height_cm=210,sill_cm=0)]
    b['analytic_requirements']=dict(target_area_m2=area,area_tolerance_m2=.01,storey_count=1,exact_room_counts={x:1 for x in ['entry','living','bedroom','kitchen','bathroom']},min_room_area_m2={'bathroom':4},facade_connected_levels=['ground'])
    return b


class Requirements(unittest.TestCase):
    def test_five_rooms_and_open_passages_in_true_semicircle(self):
        for area in (60,85):
            with self.subTest(area=area):
                b=curved_dwelling(area)
                program=[('living','sofa_two_seat_40edc992db25e1a1'),('bedroom','bed_platform_9056d7dc27e8640f'),('kitchen','kitchen_base_door_aa2dc31d20f93d20'),('bathroom','vanity_single_07b8dbfe88b142fb'),('bathroom','toilet_floor_compact_87379a5eec8b1efc')]
                b['auto_furniture']=[dict(level_id='ground',room_id=room,asset_id=asset,count=1) for room,asset in program]
                result=u.plan_design(b)
                self.assertEqual(len(result['levels'][0]['furniture']),len(program))
                self.assertTrue(result['requirements_audit']['ok'])
                self.assertEqual(len(result['levels'][0]['room_graph']['rooms']),5)
                self.assertTrue(result['levels'][0]['clearance_audit']['all_rooms_connected_to_facade_passage'])
                self.assertAlmostEqual(result['totals']['floor_area_m2'],area,places=3)
    def test_wrong_intent_blocks_plan_and_save(self):
        cases=[({'target_area_m2':100},'ANALYTIC_AREA_MISMATCH'),({'exact_room_counts':{'bedroom':2}},'ANALYTIC_ROOM_COUNT_MISMATCH'),({'storey_count':2},'ANALYTIC_STOREY_COUNT_MISMATCH'),({'min_room_area_m2':{'study':100}},'ANALYTIC_ROOM_AREA_MISMATCH'),({'facade_connected_levels':['ground']},'ANALYTIC_PASSAGE_MISMATCH'),({'mandatory_unverified':['wheelchair certification']},'ANALYTIC_MANDATORY_UNVERIFIED')]
        for requirements,code in cases:
            b=brief();b['analytic_requirements']=requirements
            with self.subTest(code=code),patch.object(u.project_store,'create') as writer:
                with self.assertRaises(CurveError) as e:u.create_design(b,owner_id='oauth|test')
                self.assertEqual(e.exception.code,code);writer.assert_not_called()
    def test_persisted_requirements_survive_source_edit(self):
        b=brief('home');b['analytic_requirements']={'target_area_m2':60,'exact_room_counts':{'bedroom':1}}
        p={'schema':'interior.house.plan.v1','plan_scope':'home','site':b['analytic_site'],'required_outline_kind':'elliptical','analytic_requirements':b['analytic_requirements']}
        self.assertTrue(project_store._evaluate_ok(p)['requirements_audit']['ok'])
        layout=copy.deepcopy(p['site']['storeys'][0]['room_layout']);layout['spaces'][1]['purpose']='study'
        changed,_,_=house_ops.apply(p,{'kind':'house_set_room_layout','level_id':'ground','room_layout':layout,'confirm_geometry_change':True})
        self.assertEqual(changed['analytic_requirements'],p['analytic_requirements'])
        with self.assertRaises(project_store.CloudError) as e:project_store._evaluate_ok(changed)
        self.assertEqual(e.exception.code,'ANALYTIC_ROOM_COUNT_MISMATCH')
