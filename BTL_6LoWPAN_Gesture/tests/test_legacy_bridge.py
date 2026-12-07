#!/usr/bin/env python3
from pathlib import Path
import sys, json, tempfile, time
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'camera'))
from legacy_bridge import send_measurement, count_mask
from local_io import atomic_json
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp);frame=0
    for a in range(6):
        for b in range(6):
            atomic_json(p/'status.json',{'session':'test','state':'ready','timestamp_ms':int(time.time()*1000),'last_frame':frame})
            frame=send_measurement(p,frame,{'a':a,'b':b,'target':0,'step':20})
            f=json.loads((p/'frame.json').read_text())
            assert f['frame']==frame and f['session']=='test'
            assert f['right'].bit_count()==a and f['left'].bit_count()==b
            assert f['present']==int(a+b>0)
    before=(p/'frame.json').read_bytes()
    atomic_json(p/'status.json',{'session':'test','state':'ready','timestamp_ms':0})
    send_measurement(p,frame,{'a':2,'b':4,'target':0,'step':20})
    assert (p/'frame.json').read_bytes()==before
    for invalid in (-1,6,True,2.5):
        try:count_mask(invalid)
        except ValueError:pass
        else:raise AssertionError(invalid)
print('LEGACY_BRIDGE_PASS: all 36 count splits, original mailbox schema, stale status rejected')
