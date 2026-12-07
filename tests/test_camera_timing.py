"""Recognition timestamp survives the worker/mailbox; overlays report real receipts."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'camera'))
from latency_view import latency_lines
from legacy_bridge import send_measurement
from local_io import atomic_json, publish


class CameraTimingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.directory = Path(self.tmp.name)
        self.state = {'session': 'current', 'state': 'ready', 'timestamp_ms': 1000000}
        atomic_json(self.directory / 'status.json', self.state)

    def frame(self):
        return json.loads((self.directory / 'frame.json').read_text(encoding='utf-8'))

    @patch('local_io.time.time', return_value=1000)
    def test_preserves_recognition_time_before_mailbox(self, _clock):
        self.assertTrue(publish(self.directory, self.state, 1, True, 7, 7,
                                recognized_ms=999930))
        frame = self.frame()
        self.assertEqual(frame['recognized_ms'], 999930)
        self.assertEqual(frame['timestamp_ms'], 1000000)
        self.assertEqual(frame['timing_source'], 'recognition')

    @patch('local_io.time.time', return_value=1000)
    def test_legacy_fallback_is_explicit(self, _clock):
        self.assertTrue(publish(self.directory, self.state, 1, True, 1, 0))
        frame = self.frame()
        self.assertEqual(frame['recognized_ms'], frame['timestamp_ms'])
        self.assertEqual(frame['timing_source'], 'publish')

    @patch('local_io.time.time', return_value=1000)
    def test_worker_preserves_recognition_and_does_not_use_capture_time(self, _clock):
        frame_id = send_measurement(self.directory, 0, {
            'present': 1, 'right': 7, 'left': 7, 'target': 0, 'step': 20,
            'captured_ms': 999650, 'recognized_ms': 999930, 'ai_ms': 280})
        self.assertEqual(frame_id, 1)
        self.assertEqual(self.frame()['recognized_ms'], 999930)
        self.assertEqual(self.frame()['timing_source'], 'recognition')
        self.assertEqual(self.frame()['ai_ms'], 280)

    @patch('local_io.time.time', return_value=1000)
    def test_slow_ai_capture_keeps_fresh_recognition_anchor(self, _clock):
        # The i686 worker can spend 800 ms in inference. The clock begins when
        # it produces a recognition, while the bridge still rejects old input.
        with patch('legacy_bridge.time.time', return_value=1000):
            frame_id = send_measurement(self.directory, 0, {
                'present': 1, 'right': 7, 'left': 0, 'target': 3, 'step': 20,
                'captured_ms': 999200, 'recognized_ms': 999970, 'ai_ms': 770})
            self.assertEqual(frame_id, 1)
            self.assertEqual(self.frame()['recognized_ms'], 999970)
            self.assertEqual(send_measurement(self.directory, frame_id, {
                'present': 1, 'right': 7, 'left': 0, 'target': 3, 'step': 20,
                'captured_ms': 998899, 'recognized_ms': 999980, 'ai_ms': 1081}), frame_id)

    @patch('local_io.time.time', return_value=1000)
    def test_ai_telemetry_does_not_change_time_anchor(self, _clock):
        publish(self.directory, self.state, 1, True, 1, 0,
                recognized_ms=999930, ai_ms=0)
        self.assertEqual(self.frame()['recognized_ms'], 999930)
        self.assertEqual(self.frame()['ai_ms'], 0)
        for value in (True, '100', -1, 60001, float('nan')):
            with self.assertRaises(ValueError):
                publish(self.directory, self.state, 2, True, 1, 0, ai_ms=value)

    @patch('local_io.time.time', return_value=1000)
    def test_bad_or_delayed_timestamp_does_not_overwrite_mailbox(self, _clock):
        publish(self.directory, self.state, 1, True, 1, 0)
        original = (self.directory / 'frame.json').read_bytes()
        for value in (True, False, 1000000.0, '1000000', float('nan'),
                      float('inf'), -1, 9007199254740992):
            with self.assertRaises(ValueError):
                publish(self.directory, self.state, 2, True, 7, 7, recognized_ms=value)
        for value in (999499, 1000201):
            self.assertFalse(publish(self.directory, self.state, 2, True, 7, 7,
                                     recognized_ms=value))
        self.assertEqual((self.directory / 'frame.json').read_bytes(), original)

    def test_overlay_distinguishes_receipt_ack_pending_and_timeout(self):
        state = {'session': 'current', 'latency': {
            'session': 'current', 'trial': 8, 'expected': 3, 'received': 1,
            'timing_source': 'recognition', 'complete': False,
            'nodes': {
                '3': {'received': True, 'confirmed': False,
                      'camera_to_node_ms': 0, 'network_ms': 0},
                '4': {'received': False},
                '5': {'received': False, 'timeout': True}}}}
        lines = latency_lines(state)
        self.assertIn('Camera -> node (wall ms)', lines)
        self.assertIn('Trial 8 | RX 1/3 | net: sim ms', lines)
        self.assertIn('L1: 0.0 | net 0.0', lines)
        self.assertIn('L2: pending', lines)
        self.assertIn('L3: TIMEOUT', lines)
        state['latency']['complete'] = True
        lines = latency_lines(state)
        self.assertIn('L1: 0.0 | net 0.0 (no ACK)', lines)
        self.assertIn('L2: TIMEOUT', lines)

    def test_missing_measurement_is_not_zero_or_previous_session(self):
        self.assertEqual(latency_lines(None), ['Camera -> node: waiting'])
        state = {'session': 'current', 'latency': {
            'session': 'old', 'nodes': {'3': {'received': True,
                                            'camera_to_node_ms': 25}}}}
        self.assertEqual(latency_lines(state), ['Camera -> node: waiting'])
        state['latency']['session'] = 'current'
        state['latency']['timing_source'] = 'publish'
        for value in (None, -1, float('nan'), float('inf'), True, '20'):
            state['latency']['nodes']['3']['camera_to_node_ms'] = value
            lines = latency_lines(state)
            self.assertEqual(lines[0], 'Publish -> node (wall ms)')
            self.assertIn('L1: received; time n/a', lines)


if __name__ == '__main__':
    unittest.main()
