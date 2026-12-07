"""Presentation mailbox stays separate from recognition/command transport."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'camera'))
from cooja_view import CoojaView


class Image:
    def __init__(self, width=640, height=480):self.shape=(height,width,3)


class Encoded:
    def tostring(self):return b'\xff\xd8fixture\xff\xd9'


class FakeCv:
    IMWRITE_JPEG_QUALITY=1
    def __init__(self):self.sizes=[];self.qualities=[]
    def resize(self, image, size):self.sizes.append(size);return Image(*size)
    def imencode(self, extension, image, quality):
        self.qualities.append(quality);return True,Encoded()


class CoojaViewTests(unittest.TestCase):
    def setUp(self):
        self.temporary=tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root=Path(self.temporary.name)
        self.cv=FakeCv();self.view=CoojaView(self.root,self.cv)
        self.status={'session':'cooja-current'}
        self.metadata={'enabled':False,'present':1,'right':7,'left':0,
                       'count_a':3,'count_b':0,'total':3,'ai_ms':45,
                       'mode':'PREVIEW - E to enable','target':0,'step':20}

    def read(self):return json.loads((self.root/'camera_view.json').read_text())

    def control(self, revision=1, action='e', **change):
        data={'session':'cooja-current','camera_session':self.view.camera_session,
              'revision':revision,'action':action,'timestamp_ms':1000000}
        data.update(change)
        (self.root/'camera_control.json').write_text(json.dumps(data))

    @patch('cooja_view.time.time',return_value=1000)
    def test_preview_when_disabled_preserves_command_mailbox(self,_clock):
        (self.root/'frame.json').write_bytes(b'original-recognition-input')
        self.assertTrue(self.view.update(Image(),self.metadata,self.status))
        view=self.read()
        self.assertFalse(view['enabled'])
        self.assertTrue(view['alive'] and view['has_image'])
        self.assertEqual(view['session'],'cooja-current')
        self.assertEqual(view['total'],3)
        self.assertEqual(view['frame'],1)
        self.assertEqual(self.cv.sizes,[],'native 640x480 preview must remain clear for reports')
        self.assertEqual((self.root/'frame.json').read_bytes(),b'original-recognition-input')
        self.assertEqual((self.root/'camera_view.jpg').read_bytes(),b'\xff\xd8fixture\xff\xd9')

    @patch('cooja_view.time.time',return_value=1000)
    def test_large_preview_preserves_aspect_and_bounds_report_file(self,_clock):
        self.view.update(Image(1920,1080),self.metadata,self.status)
        self.assertEqual(self.cv.sizes,[(960,540)])
        self.assertEqual(self.cv.qualities[0],[1,85])
        self.assertTrue(self.read()['has_image'])

    @patch('cooja_view.time.time',return_value=1000)
    def test_controls_exactly_once_and_camera_session_scoped(self,_clock):
        self.view.update(Image(),self.metadata,self.status)
        self.control();self.assertEqual(self.view.key(self.status),ord('e'))
        self.assertEqual(self.view.key(self.status),-1)
        self.control(revision=2,action='a');self.assertEqual(self.view.key(self.status),ord('a'))
        for changes in ({'camera_session':'prior-camera'},{'session':'prior-cooja'},
                        {'timestamp_ms':997999},{'timestamp_ms':1000201},
                        {'revision':True},{'revision':2},{'revision':-1},
                        {'action':'shell'},{'action':'\n'},{'timestamp_ms':1000000.0}):
            request={'revision':3};request.update(changes)
            self.control(**request)
            self.assertEqual(self.view.key(self.status),-1,changes)
        self.control(revision=3,action='q')
        self.assertEqual(self.view.key(self.status),ord('q'))

    def test_preview_throttle_new_session_and_close(self):
        with patch('cooja_view.time.time',return_value=1000):
            self.assertTrue(self.view.update(Image(),self.metadata,self.status))
            self.assertFalse(self.view.update(Image(),self.metadata,self.status))
        with patch('cooja_view.time.time',return_value=1000.1):
            self.assertFalse(self.view.update(Image(),self.metadata,self.status))
            self.assertTrue(self.view.update(Image(),self.metadata,{'session':'new-cooja'}))
            self.view.close();self.view.close()
        view=self.read()
        self.assertEqual(view['session'],'new-cooja')
        self.assertFalse(view['alive'] or view['enabled'] or view['has_image'])
        self.assertEqual(view['mode'],'CAMERA CLOSED')
        self.assertFalse(self.view.update(Image(),self.metadata,self.status))

    @patch('cooja_view.time.time',return_value=1000)
    def test_camera_error_can_clear_preview_without_fabricated_measurement(self,_clock):
        unknown=dict(self.metadata,present=None,right=None,left=None,count_a=None,
                     count_b=None,total=None,mode='CAMERA FRAME ERROR')
        self.view.update(None,unknown,self.status)
        self.assertFalse(self.read()['has_image'])
        self.assertIsNone(self.read()['total'])
        self.assertFalse((self.root/'frame.json').exists())
        self.assertFalse((self.root/'camera_view.jpg').exists())


if __name__=='__main__':unittest.main()
