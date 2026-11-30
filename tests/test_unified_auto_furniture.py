import copy
import unittest
from unittest.mock import patch
import unified_design as u
from tests.test_unified_analytic_scopes import brief
from tests.test_house_floor_room_topology import building
from wholehome.curved_geometry import CurveError

CHAIR='chair_dining_wood_4f2593547e25098c'

def req(room='living',floor='ground',count=1,asset=CHAIR):
    return dict(level_id=floor,room_id=room,asset_id=asset,count=count)

class AutoFurniture(unittest.TestCase):
    def test_deterministic_curved_room_and_home(self):
        for scope,kind,room in [('home','elliptical','living'),('room','semicircular','living')]:
            b=brief(scope,kind);b['auto_furniture']=[req(room,count=2)]
            b['analytic_site']['required_features'].append('published_floor_furniture')
            initial=copy.deepcopy(b)
            result=u.plan_design(b)
            self.assertEqual(b,initial)
            self.assertEqual(len(result['levels'][0]['furniture']),2)
            self.assertEqual(result['resolved_site'],u.plan_design(b)['resolved_site'])
            self.assertAlmostEqual(result['totals']['floor_area_m2'],60,places=3)
            self.assertTrue(all(x['glb_url'].endswith('.glb') for x in result['levels'][0]['furniture']))
    def test_multilevel_and_clearance(self):
        site=building()
        b=dict(schema='interior.design.brief.v1',scope='house',house=site,auto_furniture=[req('left','ground',2),req('left','upper',2)])
        result=u.plan_design(b)
        self.assertEqual([len(x['furniture']) for x in result['levels']],[2,2])
        self.assertTrue(all(x['position_cm'][2]==300 for x in result['levels'][1]['furniture']))
        self.assertFalse(result['full_3d_complete'])
    def test_invalid_inputs_no_save(self):
        for request in [req('missing'),req(asset='unpublished')]:
            b=brief('home');b['auto_furniture']=[request]
            with patch.object(u.project_store,'create') as writer:
                with self.assertRaises(CurveError):u.create_design(b,owner_id='oauth|test')
                writer.assert_not_called()
    def test_creation_uses_exact_same_resolved_source(self):
        b=brief('home');b['auto_furniture']=[req(count=2)]
        expected=u.plan_design(b)['resolved_site']
        with patch.object(u.project_store,'create',side_effect=RuntimeError('stop before write')) as writer:
            with self.assertRaisesRegex(RuntimeError,'stop before write'):u.create_design(b,owner_id='oauth|test')
            self.assertEqual(writer.call_args.args[0]['site'],expected)
