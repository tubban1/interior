import copy
import unittest
from tests.test_house_floor_room_topology import building
from tests.test_house_facade_clearance import opening
from wholehome.house_scene import build
from wholehome.realworld_profile import audit
from wholehome.curved_geometry import CurveError
from wholehome.house_ops import apply, level_digests
from wholehome.input_contract import UnifiedOperation
from wholehome.furnish import engine
from pydantic import TypeAdapter


def item(id='seat', **kw):
    return dict(id=id,room_id='left',asset_id='chair_dining_wood_4f2593547e25098c',position_cm=[380,650],rotation_deg=35) | kw


def furnished():
    s=building();s['storeys'][0]['furniture']=[item()];s['storeys'][1]['furniture']=[item(position_cm=[380,650])]
    s['required_features'].append('published_floor_furniture')
    return s

class HouseFurniture(unittest.TestCase):
    def test_real_manifest_assets_on_both_levels(self):
        result=build(furnished()); a,b=(l['furniture'][0] for l in result['levels'])
        source=next(x for x in engine.MANIFEST['assets'] if x['id']==a['asset_id'])
        self.assertEqual(a['glb_url'],source['public_url']);self.assertEqual(a['glb_sha256'],source['glb_sha256'])
        self.assertEqual(a['position_cm'],[380,650,0]);self.assertEqual(b['position_cm'],[380,650,300])
        self.assertEqual(len(a['footprint_cm']),4)
        self.assertIn('published_floor_furniture',result['features']); self.assertFalse(result['full_3d_complete'])
    def test_bounds_and_unpublished_asset_rejected(self):
        for patch,code in [({'asset_id':'fake'},'HOUSE_ASSET_NOT_PUBLISHED'),({'position_cm':[495,650]},'HOUSE_FURNITURE_OUTSIDE'),({'position_cm':[120,620]},'HOUSE_FURNITURE_OUTSIDE'),({'room_id':'missing'},'HOUSE_FURNITURE_INVALID')]:
            with self.subTest(patch=patch):
                s=building();s['storeys'][0]['furniture']=[item(**patch)]
                with self.assertRaises(CurveError) as e:audit(s)
                self.assertEqual(e.exception.code,code)
    def test_furniture_cannot_overlap_or_block_stairs(self):
        s=building();s['storeys'][0]['furniture']=[item(),item('other')]
        with self.assertRaises(CurveError) as e:audit(s)
        self.assertEqual(e.exception.code,'HOUSE_FURNITURE_COLLISION')
        s=building();s['storeys'][0]['furniture']=[item(position_cm=[280,300])]
        with self.assertRaises(CurveError) as e:audit(s)
        self.assertEqual(e.exception.code,'REALWORLD_CONNECTOR_BLOCKED_BY_STRUCTURE')
    def test_facade_door_approach_must_remain_free(self):
        s=building();s['storeys'][0]['facade_openings']=[opening()];s['storeys'][0]['furniture']=[item(position_cm=[150,55],rotation_deg=0)]
        with self.assertRaises(CurveError) as e:audit(s)
        self.assertEqual(e.exception.code,'HOUSE_FURNITURE_BLOCKS_OPENING')
    def test_typed_scope_edit(self):
        site=building();plan=dict(schema='interior.house.plan.v1',plan_scope='house',site=site)
        op=TypeAdapter(UnifiedOperation).validate_python(dict(kind='house_set_furniture',level_id='ground',furniture=[item()],confirm_geometry_change=True)).model_dump()
        new,affected,_=apply(plan,op)
        self.assertEqual(affected,{'ground'});self.assertEqual(level_digests(plan)['upper'],level_digests(new)['upper'])
        self.assertEqual(build(new['site'])['levels'][0]['furniture'][0]['asset_id'],item()['asset_id'])
    def test_mandatory_feature_no_fabricated_items(self):
        s=building();s['required_features'].append('published_floor_furniture')
        with self.assertRaises(CurveError) as e:build(s)
        self.assertEqual(e.exception.code,'REALWORLD_REQUIRED_FEATURE_MISSING')
