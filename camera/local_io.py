"""Same-machine mailbox only. No socket, host address or port configuration."""
import json
import os
from pathlib import Path
import time

def atomic_json(path, obj):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(path.name+'.tmp')
    tmp.write_text(json.dumps(obj,separators=(',',':')),encoding='utf-8')
    os.replace(str(tmp),str(path))

def read_status(directory):
    try:
        data=json.loads((Path(directory)/'status.json').read_text(encoding='utf-8'))
        if not isinstance(data,dict) or not isinstance(data.get('session'),str): return None
        age=time.time()*1000-float(data['timestamp_ms'])
        return data if -200<=age<=2000 else None
    except (OSError,ValueError,TypeError,KeyError):
        return None

def publish(directory,status,frame,present,right,left,target=0,step=20,recognized_ms=None,ai_ms=None):
    if not status or status.get('state') not in ('ready','busy'): return False
    if type(frame) is not int or not 0<=frame<=2147483647: raise ValueError('Invalid frame')
    if any(type(x) is not int or not 0<=x<=31 for x in (right,left)): raise ValueError('Invalid masks')
    if target not in (0,3,4,5,6,7) or not 1<=step<=100: raise ValueError('Invalid target/step')
    now_ms=int(time.time()*1000)
    timing_source='publish' if recognized_ms is None else 'recognition'
    if recognized_ms is None: recognized_ms=now_ms
    if type(recognized_ms) is not int or not 0<=recognized_ms<=9007199254740991:
        raise ValueError('Invalid recognition timestamp')
    # Reject delayed measurements rather than restarting their clock at publish.
    if not -200<=now_ms-recognized_ms<=500: return False
    if ai_ms is not None and (type(ai_ms) is not int or not 0<=ai_ms<=60000):
        raise ValueError('Invalid AI duration')
    if not present: right=left=0
    atomic_json(Path(directory)/'frame.json',{
        'session':status['session'],'frame':frame,'timestamp_ms':now_ms,
        'recognized_ms':recognized_ms,'timing_source':timing_source,'ai_ms':ai_ms,
        'present':int(bool(present)),'right':right,'left':left,'target':target,'step':step})
    return True
