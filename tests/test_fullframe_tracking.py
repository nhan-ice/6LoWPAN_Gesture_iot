"""The i686 fast path skips the palm model while known hands are tracked."""
import os
import sys
import types
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'camera'))
fake_cv = types.ModuleType('cv2')
fake_model = types.ModuleType('portable_tflite')
fake_model.Model = object
sys.modules['cv2'] = fake_cv
sys.modules['portable_tflite'] = fake_model
source = os.path.join(ROOT, 'camera', 'fullframe_vision.py')
if sys.version_info[0] < 3:
    import imp
    vision = imp.load_source('tracking_fixture', source)
else:
    import importlib.util
    spec = importlib.util.spec_from_file_location('tracking_fixture', source)
    vision = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(vision)


class TrackingTests(unittest.TestCase):
    def test_palm_scan_only_when_needed_and_reacquires_after_loss(self):
        detector = vision.FullFrameDetector.__new__(vision.FullFrameDetector)
        detector.tracks = []
        detector.frame_index = 0
        detector.scan_calls = []
        detector.track_calls = 0
        detector.fail_track = False

        def scan(self, image, result, tracks):
            self.scan_calls.append(self.frame_index)
            needed = 1 if self.frame_index < 4 else 2
            while len(result.hand_landmarks) < needed:
                result.hand_landmarks.append(object())
                tracks.append(object())
            return True

        def landmarks(self, image, rect):
            self.track_calls += 1
            return None if self.fail_track else object()

        def append(self, result, tracks, sample, rect, image):
            result.hand_landmarks.append(object())
            tracks.append(rect)
            return True

        detector._scan_palms = types.MethodType(scan, detector)
        detector._landmarks_at = types.MethodType(landmarks, detector)
        detector._append = types.MethodType(append, detector)
        image = np.zeros((480, 640, 3), np.uint8)
        for frame in range(1, 10):
            result, valid = detector.detect(image)
            self.assertTrue(valid)
            self.assertEqual(len(result.hand_landmarks), 1 if frame < 4 else 2)
        self.assertEqual(detector.scan_calls, [1, 4])
        self.assertGreater(detector.track_calls, 10)
        detector.fail_track = True
        result, valid = detector.detect(image)
        self.assertTrue(valid)
        self.assertEqual(len(result.hand_landmarks), 2)
        self.assertEqual(detector.scan_calls, [1, 4, 10])

    def test_next_roi_remains_finite_and_bounded(self):
        detector = vision.FullFrameDetector.__new__(vision.FullFrameDetector)
        image = np.zeros((480, 640, 3), np.uint8)
        xy = np.array([[300 + i % 5 * 8, 300 - i * 7] for i in range(21)], np.float32)
        old = (np.array([300, 250], np.float32), np.array([1, 0], np.float32),
               np.array([0, -1], np.float32), 260.)
        center, right, up, side = detector._next_rect(xy, old, image)
        self.assertTrue(np.isfinite(center).all() and np.isfinite(right).all())
        self.assertTrue(np.isfinite(up).all())
        self.assertTrue(48 <= side <= 896)


if __name__ == '__main__':
    unittest.main()
