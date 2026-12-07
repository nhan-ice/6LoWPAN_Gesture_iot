"""Local camera preview/telemetry and controls for the report window.

This mailbox is presentation only. It never writes frame.json or radio input.
Keep this module compatible with system Python 2.7 in the i686 VM.
Preview publication follows measured recognition output and never changes its
timestamp. Optional separate-camera mode publishes metadata without images.
"""
from __future__ import division
import json
import os
import time
import uuid

try:
    integer_types = (int, long)
    string_types = (basestring,)
except NameError:
    integer_types = (int,)
    string_types = (str,)


def _integer(value):
    return not isinstance(value, bool) and isinstance(value, integer_types)


def _atomic(path, data):
    temporary = path + '.tmp'
    with open(temporary, 'wb') as stream:
        stream.write(data)
    replace = getattr(os, 'replace', os.rename)
    replace(temporary, path)


class CoojaView(object):
    """Publish at most four previews/sec and accept each UI action once."""
    def __init__(self, runtime, cv2=None):
        self.runtime = str(runtime)
        if not os.path.isdir(self.runtime):
            os.makedirs(self.runtime)
        self.camera_session = uuid.uuid4().hex
        self.cv2 = cv2
        self.frame = 0
        self.last_update = None
        self.last_revision = -1
        self.last_session = None
        self.last_metadata = None
        self.closed = False

    def _write(self, metadata):
        _atomic(os.path.join(self.runtime, 'camera_view.json'),
                json.dumps(metadata, separators=(',', ':')).encode('utf-8'))
        self.last_metadata = metadata

    def update(self, image, metadata, status):
        if self.closed:
            return False
        now = time.time()
        session = (status or {}).get('session')
        if self.last_update is not None and 0 <= now - self.last_update < .25 and session == self.last_session:
            return False
        if session != self.last_session:
            self.last_revision = -1
        view = dict(metadata)
        has_image = False
        if image is not None:
            if self.cv2 is None:
                import cv2
                self.cv2 = cv2
            height, width = image.shape[:2]
            # Preserve the native 640x480 worker frame for legible report
            # captures; larger SDK frames may use the full 960x720 preview.
            scale = min(1., 960. / width, 720. / height)
            if scale < 1:
                image = self.cv2.resize(image, (max(1, int(round(width * scale))),
                                               max(1, int(round(height * scale)))))
            quality_flag = getattr(self.cv2, 'IMWRITE_JPEG_QUALITY',
                                   getattr(getattr(self.cv2, 'cv', None), 'CV_IMWRITE_JPEG_QUALITY', 1))
            ok, encoded = self.cv2.imencode('.jpg', image, [quality_flag, 85])
            if ok:
                raw = encoded.tostring()
                if len(raw) > 400000:
                    ok, encoded = self.cv2.imencode('.jpg', image, [quality_flag, 65])
                    raw = encoded.tostring() if ok else b''
                if raw and len(raw) <= 512000:
                    _atomic(os.path.join(self.runtime, 'camera_view.jpg'), raw)
                    has_image = True
        self.frame += 1
        view.update({'camera_session': self.camera_session, 'session': session,
                     'timestamp_ms': int(time.time() * 1000), 'frame': self.frame,
                     'alive': True, 'has_image': has_image,
                     'control_revision': self.last_revision})
        self._write(view)
        self.last_update = now
        self.last_session = session
        return True

    def key(self, status):
        """Return a keyboard code, or -1. Ignore stale/repeated/foreign actions."""
        try:
            path = os.path.join(self.runtime, 'camera_control.json')
            if os.path.getsize(path) > 2048:
                return -1
            with open(path, 'r') as stream:
                control = json.load(stream)
            session = (status or {}).get('session')
            if not isinstance(control, dict) or not isinstance(session, string_types):
                return -1
            revision, stamp = control.get('revision'), control.get('timestamp_ms')
            action = control.get('action')
            if (control.get('session') != session or
                    control.get('camera_session') != self.camera_session or
                    not _integer(revision) or revision < 0 or
                    not _integer(stamp) or not -200 <= time.time() * 1000 - stamp <= 2000 or
                    not isinstance(action, string_types) or len(action) != 1 or
                    action not in 'eazxcvb12345[]q'):
                return -1
            if session != self.last_session:
                self.last_revision = -1
                self.last_session = session
            if revision <= self.last_revision:
                return -1
            self.last_revision = revision
            return ord(action)
        except (IOError, OSError, ValueError, TypeError):
            return -1

    def close(self):
        if self.closed:
            return
        self.closed = True
        view = dict(self.last_metadata or {})
        view.update({'camera_session': self.camera_session, 'session': self.last_session,
                     'timestamp_ms': int(time.time() * 1000), 'frame': self.frame,
                     'alive': False, 'has_image': False, 'enabled': False,
                     'control_revision': self.last_revision,
                     'mode': 'CAMERA CLOSED'})
        self._write(view)
