#!/usr/bin/env python3
"""Actual landmark masks, presence, stale frames, sessions; no Cooja or camera."""
from pathlib import Path
import json,sys,tempfile,time
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'camera'))
from legacy_bridge import send_measurement
from local_io import atomic_json
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp);frame=0
    def status():
        atomic_json(d/'status.json',{'session':'model','state':'ready','timestamp_ms':int(time.time()*1000),'last_frame':frame})
    def sample(a,b,present=1,age=0):
        return {'right':a,'left':b,'present':present,'target':0,'step':20,'captured_ms':int(time.time()*1000)-age}
    for a in range(32):
        for b in range(32):
            status();frame=send_measurement(d,frame,sample(a,b))
            f=json.loads((d/'frame.json').read_text());assert (f['right'],f['left'],f['present'])==(a,b,1)
    status();frame=send_measurement(d,frame,sample(0,0,0));assert json.loads((d/'frame.json').read_text())['present']==0
    before=(d/'frame.json').read_bytes();status();assert send_measurement(d,frame,sample(31,1,age=1000))==frame
    assert (d/'frame.json').read_bytes()==before
    for x in [sample(32,0),sample(1,0,0),sample(1,1,True)]:
        try:send_measurement(d,frame,x)
        except ValueError:pass
        else:raise AssertionError(x)
    assert (d/'frame.json').read_bytes()==before
print('AI_MAILBOX_PASS: all 1024 actual masks, presence, stale input and invalid masks')
