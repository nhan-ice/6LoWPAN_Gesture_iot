"""Report/separate camera modes retain controls and recognition transport."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import time
import types
import unittest
from unittest.mock import patch

import numpy as np

base=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(base/'camera'))
from window_layout import WindowLayout,camera_canvas


class FakeCv(types.ModuleType):
    def __init__(self):
        super().__init__('cv2')
        self.moves=[];self.windows=[];self.resizes=[];self.drawn=[];self.encoded=[]
        self.sets=[]
        self.keys=[ord('e'),ord('q')];self.samples=0;self.released=False
    def namedWindow(self,name,flag):self.windows.append((name,flag))
    def resizeWindow(self,*args):self.resizes.append(args)
    def moveWindow(self,*args):self.moves.append(args)
    def resize(self,image,size):
        self.drawn.append(size)
        return np.full((size[1],size[0],3),200,np.uint8)
    def getTextSize(self,text,font,scale,thickness):return ((int(len(text)*12*scale),10),0)
    def putText(self,*args):pass
    def imencode(self,extension,image,quality):
        self.encoded.append(image.shape)
        return True,types.SimpleNamespace(tostring=lambda:b'\xff\xd8report-fixture\xff\xd9')
    def flip(self,image,direction):return image
    def imshow(self,*args):pass
    def waitKey(self,delay):return self.keys.pop(0)
    def destroyAllWindows(self):pass
    def VideoCapture(self,camera):return self
    def isOpened(self):return True
    def set(self,*args):self.sets.append(args)
    def read(self):self.samples+=1;return True,np.zeros((480,640,3),np.uint8)
    def release(self):self.released=True


class WindowLayoutTests(unittest.TestCase):
    def status(self,session='current'):
        return {'session':session,'window_layout':{'session':session,
            'camera':{'x':10,'y':20,'width':400,'height':500}}}

    def load_worker(self,cv):
        vision=types.ModuleType('vision')
        vision.FingerTracker=lambda:types.SimpleNamespace(reset=lambda:None)
        vision.finger_total=lambda a,b:bin(a).count('1')+bin(b).count('1')
        fullframe=types.ModuleType('fullframe_vision')
        fullframe.FullFrameDetector=lambda *args:object()
        fullframe.annotate=lambda *args:None
        portable=types.ModuleType('portable_tflite');portable.backend=lambda:'test-only'
        spec=importlib.util.spec_from_file_location('capture_layout_fixture',base/'camera/fullframe_capture.py')
        worker=importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules,{'cv2':cv,'vision':vision,
                                    'fullframe_vision':fullframe,'portable_tflite':portable}):
            spec.loader.exec_module(worker)
        worker.infer=lambda *args:(types.SimpleNamespace(hand_landmarks=[]),(1,1,0),'')
        return worker

    def test_open_retries_transient_vmware_camera_failure(self):
        cv=FakeCv();worker=self.load_worker(cv);closed=[]
        unavailable=types.SimpleNamespace(isOpened=lambda:False,
                                          release=lambda:closed.append(True))
        with patch.object(cv,'VideoCapture',side_effect=[unavailable,cv]) as capture, \
             patch.object(worker.time,'sleep') as sleep:
            self.assertIs(worker.open_camera(0,attempts=2,pause=.1),cv)
        self.assertEqual(capture.call_count,2)
        self.assertEqual(closed,[True])
        sleep.assert_called_once_with(.1)
        with patch.object(cv,'VideoCapture',return_value=unavailable), \
             patch.object(worker.time,'sleep'):
            self.assertIsNone(worker.open_camera(0,attempts=2,pause=.1))
        self.assertEqual(len(closed),3)

    def test_legacy_v4l_skips_unsupported_fourcc_and_buffer_properties(self):
        cv=FakeCv();cv.__version__='2.4.9.1';worker=self.load_worker(cv)
        output=io.StringIO()
        with contextlib.redirect_stderr(output):
            worker.configure_camera(cv,640,480,15,'MJPG')
        self.assertEqual([setting[0] for setting in cv.sets],[3,4,5])
        self.assertIn('default pixel format',output.getvalue())
        modern=FakeCv();modern.__version__='4.11.0';worker.cv2=modern
        worker.configure_camera(modern,640,480,15,'MJPG')
        self.assertEqual([setting[0] for setting in modern.sets],[6,3,4,5,38])

    def test_position_once_per_layout_and_preserve_later_manual_moves(self):
        cv=FakeCv();layout=WindowLayout();state=self.status()
        self.assertEqual(layout.apply(cv,'camera',state),(384,462))
        layout.apply(cv,'camera',state)
        self.assertEqual(cv.moves,[('camera',10,20)])
        state['window_layout']['camera']['x']=30
        layout.apply(cv,'camera',state)
        self.assertEqual(cv.moves[-1],('camera',30,20))

    def test_foreign_session_and_invalid_rectangles_do_not_move_camera(self):
        cv=FakeCv();layout=WindowLayout();state=self.status()
        state['window_layout']['session']='previous'
        layout.apply(cv,'camera',state)
        for value in (True,'400',-1,100000):
            state=self.status();state['window_layout']['camera']['width']=value
            layout.apply(cv,'camera',state)
        self.assertEqual(cv.moves,[])

    def test_whole_camera_image_is_letterboxed_without_cropping(self):
        cv=FakeCv();frame=np.ones((480,640,3),np.uint8)
        canvas=camera_canvas(cv,np,frame,[('test',(255,255,255),.44)],(400,500))
        self.assertEqual(canvas.shape,(500,400,3))
        self.assertEqual(cv.drawn,[(400,300)])
        self.assertTrue(np.all(canvas[30:310]==200))
        self.assertTrue(np.all(frame==1),'display must not mutate recognition image')

    def test_live_worker_opens_separate_window_and_sends_only_after_keyboard_enable(self):
        cv=FakeCv()
        worker=self.load_worker(cv)
        with tempfile.TemporaryDirectory() as tmp:
            state=self.status();state['state']='ready';state['timestamp_ms']=int(time.time()*1000)
            (Path(tmp)/'status.json').write_text(json.dumps(state))
            output=io.StringIO()
            with patch.object(sys,'argv',['camera','--runtime',tmp,'--ui','separate']),contextlib.redirect_stdout(output):
                self.assertEqual(worker.main(),0)
            samples=[json.loads(line) for line in output.getvalue().splitlines()]
            self.assertEqual(len(samples),1,'paused preview must not fabricate a sensor frame')
            self.assertEqual((samples[0]['present'],samples[0]['right'],samples[0]['left']),(1,1,0))
            self.assertIn('recognized_ms',samples[0])
            self.assertEqual(len(cv.windows),1)
            self.assertEqual(len(cv.moves),1)
            self.assertFalse((Path(tmp)/'camera_view.jpg').exists(),'separate camera must not publish JPEGs')
            self.assertFalse((Path(tmp)/'camera_control.json').exists(),'camera uses its own keyboard')
            self.assertTrue(cv.released)

    def test_default_report_worker_publishes_large_preview_without_an_extra_window(self):
        cv=FakeCv();worker=self.load_worker(cv)
        with tempfile.TemporaryDirectory() as tmp:
            state=self.status();state['state']='ready';state['timestamp_ms']=int(time.time()*1000)
            (Path(tmp)/'status.json').write_text(json.dumps(state))
            output=io.StringIO()
            with patch.object(sys,'argv',['camera','--runtime',tmp]), \
                 patch.object(worker.CoojaView,'key',side_effect=[ord('e'),ord('q')]), \
                 contextlib.redirect_stdout(output):
                self.assertEqual(worker.main(),0)
            samples=[json.loads(line) for line in output.getvalue().splitlines()]
            self.assertEqual(len(samples),1,'paused preview must not fabricate input')
            self.assertIn('recognized_ms',samples[0])
            self.assertEqual(cv.windows,[],'the report UI owns the single visible window')
            self.assertEqual(cv.moves,[])
            self.assertEqual(cv.encoded,[(480,640,3)],'report preview retains native camera resolution')
            self.assertTrue((Path(tmp)/'camera_view.jpg').exists())
            self.assertTrue(cv.released)


if __name__=='__main__':unittest.main()
