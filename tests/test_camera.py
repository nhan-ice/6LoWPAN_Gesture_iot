import json
from pathlib import Path
import sys
import tempfile
import time
import unittest
from math import sin,cos,pi
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'camera'))
from vision import FingerTracker,pose_number,finger_total,angle
from local_io import atomic_json,read_status,publish

class FlexibleCameraTests(unittest.TestCase):
    def test_all_finger_combinations(self):
        for a in range(32):
            for b in range(32):
                total=bin(a).count("1")+bin(b).count("1")
                self.assertEqual(finger_total(a,b),total)
                self.assertEqual(pose_number(a,b),total if 1<=total<=6 else 0)
        self.assertEqual(pose_number(17,0),2)
        for a,b in [(7,7),(15,3),(31,1),(3,15),(1,31)]:
            self.assertEqual(pose_number(a,b),6)
    def test_angle_rotation(self):
        self.assertAlmostEqual(angle((0,0,0),(1,0,0),(2,0,0)),180)
        self.assertAlmostEqual(angle((0,0,0),(0,1,0),(0,2,0)),180)
    def test_individual_finger_geometry(self):
        fixture=json.loads((Path(__file__).parent/'fixtures/open_hand_landmarks.json').read_text())
        opened=fixture['points']
        for mask in range(32):
            points=[list(p) for p in opened]
            if not mask&1:
                points[3]=list(points[1]);points[4]=list(points[0])
            for j,(mcp,pip,dip,tip) in enumerate(((5,6,7,8),(9,10,11,12),(13,14,15,16),(17,18,19,20)),1):
                if not mask&(1<<j):
                    away=[opened[mcp][k]-opened[0][k] for k in range(3)]
                    points[pip]=[opened[mcp][k]+.2*away[k] for k in range(3)]
                    points[dip]=list(opened[mcp])
                    points[tip]=[opened[mcp][k]-.3*away[k] for k in range(3)]
            for rotation in (0,pi/2,pi,pi*3/2):
                rotated=[(cos(rotation)*x-sin(rotation)*y,sin(rotation)*x+cos(rotation)*y,z) for x,y,z in points]
                self.assertEqual(FingerTracker().mask(rotated,'Right'),mask)
    def test_projection_fallback(self):
        fixture=json.loads((Path(__file__).parent/'fixtures/two_finger_projection.json').read_text())
        self.assertEqual(FingerTracker().mask(fixture['world_points'],'Right',fixture['image_points']),6)
    def test_mailbox(self):
        with tempfile.TemporaryDirectory() as d:
            status={'session':'new','state':'ready','timestamp_ms':int(time.time()*1000)}
            atomic_json(Path(d)/'status.json',status)
            self.assertEqual(read_status(d)['session'],'new')
            self.assertTrue(publish(d,status,1,True,7,7))
            data=json.loads((Path(d)/'frame.json').read_text())
            self.assertEqual((data['right'],data['left']),(7,7))
            self.assertFalse(publish(d,None,2,True,7,7))
            with self.assertRaises(ValueError):publish(d,status,3,True,32,7)
            status['timestamp_ms']-=3000;atomic_json(Path(d)/'status.json',status)
            self.assertIsNone(read_status(d))
if __name__=='__main__':unittest.main()
