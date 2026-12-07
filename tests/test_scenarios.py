#!/usr/bin/env python3
"""Check generated roles/paths and the absence of external host bridges."""
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
base=Path(__file__).resolve().parent.parent
# The generated CSC references project sources relative to its location.
# Keep the fixture on the same volume as the project on Windows.
with tempfile.TemporaryDirectory(dir=base) as tmp:
    for topology in ['1hop','multihop']:
        for load in [0,20]:
            p=Path(tmp)/'scenario.csc'
            subprocess.check_call([sys.executable,str(base/'tools/make_scenario.py'),
                '--topology',topology,'--load',str(load),'--output',str(p)],stdout=subprocess.DEVNULL)
            text=p.read_text();root=ET.fromstring(text)
            assert 'serial_socket' not in text and 'SerialSocket' not in text
            sim=root.find('simulation');motes=sim.findall('mote');types=sim.findall('motetype')
            assert len(motes)==(8 if load else 7) and len(types)==(4 if load else 3)
            programs=[]
            for t in types:
                source=Path(t.find('source').text.replace('[CONFIG_DIR]',str(p.parent))).resolve()
                assert source.is_file(),source
                programs.append(source.name)
                assert 'make clean' not in t.find('commands').text
            assert sorted(programs)==sorted(['rpl-root.c','edge-mock.c','light-stub.c']+(['traffic.c'] if load else []))
            ids={t.find('identifier').text for t in types}
            assert all(m.find('motetype_identifier').text in ids for m in motes)
    p=Path(tmp)/'camera.csc'
    subprocess.check_call([sys.executable,str(base/'tools/make_scenario.py'),
        '--input','camera','--output',str(p)],stdout=subprocess.DEVNULL)
    text=p.read_text()
    assert 'edge-camera.c' in text and 'edge-mock.c' not in text
    assert 'btl.camera.dir' in text and 'serial_socket' not in text
    assert 'AttributeVisualizerSkin' in text
    camera_root=ET.fromstring(text)
    visualizer=next(p for p in camera_root.findall('plugin')
                    if p.text=='org.contikios.cooja.plugins.Visualizer')
    assert visualizer.find('./plugin_config/moterelations').text=='true'
    script=camera_root.find('./plugin/plugin_config/script').text
    for name in ('camera_latency.js','camera_view.js','camera_dashboard_model.js','camera_dashboard.js','camera_local.js'):
        assert (base/'tools'/name).read_text(encoding='utf-8') in script
    assert 'CameraAnnotations' not in script
assert not (base/'firmware/gesture-net.c').exists()
for p in (base/'firmware').glob('*'):
    if p.suffix in ['.c','.h']:
        s=p.read_text()
        assert 'socket(' not in s and '60002' not in s
assert '#define UIP_CONF_TCP 0' in (base/'firmware/project-conf.h').read_text()
for p in (base/'camera').glob('*.py'):
    assert 'import socket' not in p.read_text() and '60002' not in p.read_text()
print('SCENARIOS_PASS: donor roles, paths, 7/8 motes, no external bridge')
