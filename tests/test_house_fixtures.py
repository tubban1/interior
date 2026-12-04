import copy
import unittest
from tests.test_house_floor_room_topology import building
from tests.test_house_facade_clearance import opening
from wholehome.house_scene import build
from wholehome.curved_geometry import CurveError
from wholehome.input_contract import UnifiedOperation
from pydantic import TypeAdapter

def site():
    s=building();l=s['storeys'][0]
    l['facade_openings']=[opening(width_cm=91.65),opening('window',offset_cm=650,kind='window',width_cm=126,height_cm=140,sill_cm=90)]
    l['furniture']=[dict(id='desk',room_id='left',asset_id='desk_simple_2e35b07f487adc4a',position_cm=[370,650],rotation_deg=0)]
    l['fixtures']=[
      dict(id='door_leaf',room_id='left',asset_id='door_flush_a945499bc003f741',mount='opening',wall_id='exterior_1',opening_id='entrance'),
      dict(id='fixed_window',room_id='lower',asset_id='window_fixed_0366a3fd7669c807',mount='opening',wall_id='exterior_1',opening_id='window'),
      dict(id='picture',room_id='left',asset_id='picture_frame_rect_f029f741d418a920',mount='wall',wall_id='exterior_4',offset_cm=100,bottom_cm=140),
      dict(id='light',room_id='left',asset_id='ceiling_panel_acoustic_d135dd0d4883ecaa',mount='ceiling',position_cm=[360,650],rotation_deg=0),
      dict(id='candle',room_id='left',asset_id='candle_pillar_825808210eb2d9c5',mount='surface',host_id='desk',surface_name='top',position_cm=[370,650],rotation_deg=0)]
    return s

class Fixtures(unittest.TestCase):
    def test_all_four_mounts_and_real_closed_door(self):
        s=site();out=build(s);l=out['levels'][0];items={i['id']:i for i in l['fixtures']}
        self.assertEqual(set(items),{'door_leaf','fixed_window','picture','light','candle'})
        self.assertEqual(items['candle']['z_range_cm'][0],75)
        self.assertEqual(items['light']['z_range_cm'][1],270)
        self.assertTrue(items['door_leaf']['blocks_walk'])
        self.assertFalse(items['light']['blocks_walk'])
        self.assertFalse(l['clearance_audit']['facade_passages'])
        self.assertTrue(all(i['glb_url'].endswith('.glb') for i in items.values()))
        self.assertIn('published_fixtures',out['features'])
    def test_bad_mount_fit_host_and_collision(self):
        for index,change in [(0,{'room_id':'upper'}),(1,{'asset_id':'door_flush_a945499bc003f741'}),(2,{'offset_cm':0}),(3,{'asset_id':'lamp_pendant_dome_1163e06d94adbc80'}),(4,{'position_cm':[0,0]})]:
            with self.subTest(index=index):
                s=site();s['storeys'][0]['fixtures'][index].update(change)
                with self.assertRaises(CurveError):build(s)
    def test_opening_move_preserves_exact_product_fit(self):
        s=site();before=build(s)['levels'][0]['fixtures'][0]
        s['storeys'][0]['facade_openings'][0]['offset_cm']=120
        after=build(s)['levels'][0]['fixtures'][0]
        self.assertAlmostEqual(after['position_cm'][0]-before['position_cm'][0],20)
        s['storeys'][0]['facade_openings'][0]['width_cm']=100
        with self.assertRaises(CurveError) as e:build(s)
        self.assertEqual(e.exception.code,'FIXTURE_PRODUCT_FIT')
    def test_explicit_fixture_edit_schema(self):
        s=site();op=TypeAdapter(UnifiedOperation).validate_python(dict(kind='house_set_fixtures',level_id='ground',fixtures=s['storeys'][0]['fixtures'],confirm_geometry_change=True))
        self.assertEqual(op.kind,'house_set_fixtures')
