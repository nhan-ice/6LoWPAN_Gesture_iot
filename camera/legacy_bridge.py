#!/usr/bin/env python3
"""Run the 32-bit AI worker and forward fresh measured masks using original local_io."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from local_io import read_status, publish


def count_mask(count):
    if type(count) is not int or not 0 <= count <= 5:
        raise ValueError('invalid finger count')
    return (1 << count) - 1


def send_measurement(runtime, frame, data):
    if 'right' in data or 'left' in data:
        a,b=data['right'],data['left']
        present=data['present']
        stamp=data['captured_ms']
        if any(type(m) is not int or not 0<=m<=31 for m in (a,b)):
            raise ValueError('invalid measured finger mask')
        if type(present) is not int or present not in (0,1) or (not present and (a or b)):
            raise ValueError('invalid hand presence')
        if type(stamp) is not int or not -200<=time.time()*1000-stamp<=1100:
            return frame
    else:
        # Compatibility for old count-only regression fixtures.
        a,b=count_mask(data['a']),count_mask(data['b'])
        present=bool(a or b)
    target,step=data['target'],data['step']
    if type(target) is not int or type(step) is not int:
        raise ValueError('invalid target or step')
    state=read_status(runtime)
    frame=max(frame+1,int((state or {}).get('last_frame',-1))+1)
    publish(runtime,state,frame,present,a,b,target,step,
            recognized_ms=data.get('recognized_ms'),ai_ms=data.get('ai_ms'))
    return frame


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--runtime',type=Path,required=True)
    p.add_argument('--system-python',default='/usr/bin/python2.7')
    args,rest=p.parse_known_args()
    # Don't accept a second runtime argument via a worker flag.
    worker=Path(__file__).with_name('fullframe_capture.py')
    env=dict(os.environ);env.pop('PYTHONHOME',None);env.pop('PYTHONPATH',None);env.pop('VIRTUAL_ENV',None)
    cmd=[args.system_python,'-u',str(worker),'--runtime',str(args.runtime)]+rest
    process=subprocess.Popen(cmd,stdout=subprocess.PIPE,text=True,bufsize=1,env=env)
    frame=0
    try:
        for line in process.stdout:
            try:frame=send_measurement(args.runtime,frame,json.loads(line))
            except (ValueError,TypeError,KeyError) as exc:
                print('Ignored invalid camera sample: '+str(exc),file=sys.stderr)
        return process.wait()
    except KeyboardInterrupt:
        return 130
    finally:
        if process.poll() is None:
            process.terminate()
            try:process.wait(timeout=3)
            except subprocess.TimeoutExpired:process.kill();process.wait()
        process.stdout.close()

if __name__=='__main__':sys.exit(main())
