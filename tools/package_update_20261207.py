#!/usr/bin/env python3
"""Build the VM overlay package without cached models, builds, logs or clones."""
from pathlib import Path
import hashlib
import zipfile
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parent.parent
out = root / 'updates' / 'BTL_Camera_PerLight_Fast_20261207.zip'
sha_file = out.with_suffix('.sha256.txt')
paths = []
for folder, suffixes in (
    ('firmware', {'.c', '.h', '.inc'}),
    ('camera', {'.py', '.txt', '.apt'}),
    ('tools', {'.js', '.py', '.sh', '.config'}),
    ('tests', {'.c', '.py', '.js', '.json'}),
    ('docs', {'.md', '.json'}),
):
    paths.extend(p for p in (root / folder).rglob('*')
                 if p.is_file() and p.suffix in suffixes
                 and '__pycache__' not in p.parts)
paths.extend(root / name for name in (
    'firmware/Makefile', 'README.md', 'CHANGELOG.md', 'demo_camera.csc',
    'results/VERIFICATION.md', 'updates/INSTALL_20261207.md'))
paths = sorted(set(paths))
required = {'firmware/edge-camera.c', 'firmware/edge-sender.inc',
            'firmware/project-conf.h', 'camera/fullframe_vision.py',
            'tools/camera_local.js', 'tools/camera_dashboard.js',
            'tools/run_camera_demo.sh', 'demo_camera.csc'}
names = {p.relative_to(root).as_posix() for p in paths}
assert required <= names
assert all(p.is_file() for p in paths)
script = ET.parse(str(root / 'demo_camera.csc')).find('./plugin/plugin_config/script').text
for name in ('camera_latency.js', 'camera_annotations.js', 'camera_view.js',
             'camera_dashboard_model.js', 'camera_dashboard.js', 'camera_local.js'):
    assert (root / 'tools' / name).read_text(encoding='utf-8') in script
with zipfile.ZipFile(str(out), 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in paths:
        z.write(str(p), p.relative_to(root).as_posix())
with zipfile.ZipFile(str(out)) as z:
    assert z.testzip() is None
    assert set(z.namelist()) == names
digest = hashlib.sha256(out.read_bytes()).hexdigest()
sha_file.write_text('{}  {}\n'.format(digest, out.name), encoding='ascii')
print('PACKAGED {} files, {} bytes, SHA256 {}'.format(len(paths), out.stat().st_size, digest))
