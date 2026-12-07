"""Separate camera window placement shared by Python 2.7 and Python 3.

Only display pixels and window geometry are handled here. Recognition samples
and their timestamps are produced before this code runs.
"""
from __future__ import division

try:
    integer_types = (int, long)
except NameError:
    integer_types = (int,)


def _integer(value):
    return not isinstance(value, bool) and isinstance(value, integer_types)


def _constant(cv, name, old, default):
    return getattr(cv, name, getattr(getattr(cv, 'cv', None), old, default))


class WindowLayout(object):
    """Apply an automatic position once; later manual moves remain untouched."""
    def __init__(self):
        self.applied = None
        self.size = (640, 620)

    def apply(self, cv, name, status):
        if not isinstance(status, dict):
            return self.size
        layout = status.get('window_layout')
        if not isinstance(layout, dict) or layout.get('session') != status.get('session'):
            return self.size
        rect = layout.get('camera')
        if not isinstance(rect, dict):
            return self.size
        values = [rect.get(key) for key in ('x', 'y', 'width', 'height')]
        if not all(_integer(value) for value in values):
            return self.size
        x, y, width, height = values
        if not (-32768 <= x <= 32767 and -32768 <= y <= 32767 and
                240 <= width <= 8192 and 240 <= height <= 8192):
            return self.size
        signature = (layout['session'], x, y, width, height)
        if signature != self.applied:
            # The layout describes outer windows. Leave room for normal Linux
            # title bars/borders so the camera cannot overlap the dashboard.
            client = (max(224, width - 16), max(202, height - 38))
            try:
                cv.resizeWindow(name, client[0], client[1])
                cv.moveWindow(name, x, y)
            except Exception:
                # A missing window-manager operation must not stop recognition.
                return self.size
            self.applied = signature
            self.size = client
        return self.size


def open_camera_window(cv, name):
    flag = _constant(cv, 'WINDOW_NORMAL', 'CV_WINDOW_NORMAL', 0)
    # The composed canvas already preserves the image aspect. Let the window
    # use its assigned rectangle rather than adding toolkit aspect constraints.
    flag |= _constant(cv, 'WINDOW_FREERATIO', 'CV_WINDOW_FREERATIO', 256)
    cv.namedWindow(name, flag)


def camera_canvas(cv, np, frame, lines, size):
    """Letterbox the whole camera frame above readable status/control lines."""
    width, height = size
    footer = min(148, max(112, int(height * .28)))
    image_height = max(1, height - footer)
    canvas = np.zeros((height, width, 3), np.uint8)
    source_height, source_width = frame.shape[:2]
    scale = min(width / float(source_width), image_height / float(source_height))
    drawn_width = max(1, int(round(source_width * scale)))
    drawn_height = max(1, int(round(source_height * scale)))
    image = cv.resize(frame, (drawn_width, drawn_height))
    x = (width - drawn_width) // 2
    y = (image_height - drawn_height) // 2
    canvas[y:y + drawn_height, x:x + drawn_width] = image
    font = _constant(cv, 'FONT_HERSHEY_SIMPLEX', 'CV_FONT_HERSHEY_SIMPLEX', 0)
    antialias = _constant(cv, 'LINE_AA', 'CV_AA', 16)
    pitch = max(14, (footer - 10) // max(1, len(lines)))
    for index, entry in enumerate(lines):
        message, color, requested_scale = entry
        font_scale = requested_scale
        while font_scale > .25 and cv.getTextSize(message, font, font_scale, 1)[0][0] > width - 18:
            font_scale -= .025
        cv.putText(canvas, message, (9, image_height + 15 + pitch * index),
                   font, font_scale, color, 1, antialias)
    return canvas
