#!/usr/bin/env python3
"""Exercise actual local-file -> Edge gate -> CoAP -> lights -> ACK in Cooja.
Masks are scripted inputs, not claims about camera recognition accuracy.
"""
import argparse
import csv
from pathlib import Path
import subprocess
import sys
import time
base=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(base/'camera'))
from local_io import read_status,publish

def main():
    p=argparse.ArgumentParser();p.add_argument('contiki',type=Path)
    p.add_argument('--java',default='java');p.add_argument('--output',type=Path,default=base/'results/camera_local')
    a=p.parse_args();contiki=a.contiki.resolve();out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
    mailbox=out/'mailbox';mailbox.mkdir(exist_ok=True)
    scenario=out/'scenario.csc'
    subprocess.check_call([sys.executable,str(base/'tools/make_scenario.py'),'--input','camera',
        '--topology','multihop','--load','0','--contiki',str(contiki),'--output',str(scenario)])
    cases=[(1,0,3),(2,0,3),(4,0,3),(8,0,3),(16,0,3),(17,0,3),(1,1,3),
           (5,2,3),(5,10,3),(21,6,3),(31,1,3),(15,3,3),(7,7,3),(3,15,3),(1,31,3),(5,10,0)]
    args=[a.java,'-Xmx1024m','-Dbtl.camera.dir='+str(mailbox),'-Dbtl.camera.test_results='+str(len(cases)),
        '-jar',str(contiki/'tools/cooja/dist/cooja.jar'),'-nogui='+str(scenario),'-contiki='+str(contiki),
        '-external_tools_config='+str(base/'tools/cooja-local.config')]
    frame=0;records=[]
    console=(out/'console.log').open('w')
    proc=subprocess.Popen(args,cwd=str(out),stdout=console,stderr=subprocess.STDOUT)
    def send(r,l,target=3,present=True):
        nonlocal frame
        s=read_status(mailbox)
        if not s:return None
        frame=max(frame+1,int(s.get('last_frame',-1))+1)
        publish(mailbox,s,frame,present,r,l,target,20)
        return s
    def hold(r,l,seconds,target=3,present=True):
        end=time.monotonic()+seconds
        while time.monotonic()<end:
            if proc.poll() is not None:raise RuntimeError('Cooja exited; inspect console.log')
            send(r,l,target,present);time.sleep(.05)
    try:
        until=time.monotonic()+120
        while time.monotonic()<until:
            if proc.poll() is not None:raise RuntimeError('Cooja failed during startup')
            status=read_status(mailbox)
            if status and status['state']=='ready':break
            time.sleep(.05)
        else:raise RuntimeError('No CAM,READY')
        # Seven/ten fingers are displayed but must not execute any command.
        hold(31,31,1);hold(31,3,1);hold(0,0,.45,present=False)
        assert not read_status(mailbox).get('test_results')
        for index,(r,l,target) in enumerate(cases):
            number=bin(r).count("1")+bin(l).count("1");start_frame=frame+1;until=time.monotonic()+50
            while time.monotonic()<until:
                status=send(r,l,target)
                result=(status or {}).get('result')
                if result and result['frame']>=start_frame:
                    assert result['number']==number and result['confirmed']==result['expected']
                    assert result['expected']==(5 if number==6 or target==0 else 1)
                    records.append(result)
                    break
                if proc.poll() is not None:
                    status=read_status(mailbox);result=(status or {}).get('result')
                    if result and result['frame']>=start_frame:
                        assert result['number']==number and result['confirmed']==result['expected']
                        records.append(result);break
                    raise RuntimeError('Cooja exited before expected result')
                time.sleep(.05)
            else:raise RuntimeError('No result for case '+str(index))
            if index==10:
                # Keep total six, switch from 5+1 to 4+2 and 3+3: no repeat.
                previous=read_status(mailbox)['test_results']
                hold(15,3,.8);hold(7,7,.8)
                assert read_status(mailbox)['test_results']==previous
            if index<len(cases)-1:hold(0,0,.45,present=False)
        assert proc.wait(timeout=10)==0
        log=(out/'COOJA.testlog').read_text();assert 'TEST OK' in log
        sends=[];acks=[];applies=[]
        for line in log.splitlines():
            if ',BTL,SEND,' in line:sends.append(line)
            if ',BTL,ACK,' in line:acks.append(line)
            if ',BTL,APPLY,' in line:applies.append(line)
            assert not any(s in line for s in ['BTL,FAIL,','BTL,BAD_ACK,','CAM,BAD_FRAME','BTL,FATAL'])
        expected=sum(5 if bin(r).count("1")+bin(l).count("1")==6 or t==0 else 1 for r,l,t in cases)
        assert len(sends)==len(acks)==len(applies)==expected==40
        # Regress the video failure: classic Erbium must finish one CON request
        # before Edge starts the next, including the deep route to mote 5.
        outstanding=None
        for line in log.splitlines():
            if not line.startswith('EVT,'):
                continue
            fields=line.split(',')
            if len(fields)>5 and fields[3:5]==['BTL','SEND']:
                assert outstanding is None, 'overlapping CoAP requests'
                outstanding=fields[5]
            elif len(fields)>5 and fields[3:5]==['BTL','ACK']:
                assert outstanding==fields[5], 'ACK/sequence mismatch'
                outstanding=None
        assert outstanding is None
        status=read_status(mailbox)
        with (mailbox/status['latency_file']).open(newline='') as f:
            timings=list(csv.DictReader(f))
        assert len(timings)==expected
        assert len(set((r['session'],r['seq'],r['node']) for r in timings))==expected
        for r in timings:
            assert r['received']==r['confirmed']=='1'
            assert r['timing_source']=='publish'  # Scripted masks, not an AI recognition benchmark.
            assert float(r['camera_to_node_ms'])>=float(r['trigger_to_node_ms'])>=0
            assert float(r['input_to_node_sim_ms'])>=float(r['network_ms'])>=0
            assert float(r['rtt_ms'])>=float(r['network_ms'])
        assert status['latency']['complete'] and status['latency']['received']==status['latency']['expected']
        text='CAMERA_LOCAL_PASS: 16 gestures / 40 CoAP commands; all ACKs and per-node latency rows; five individual fingers; all splits of six; no duplicate while total stays six; 7/10 ignored\n'
        (out/'verification.txt').write_text(text);print(text)
    finally:
        if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
        console.close()
if __name__=='__main__':main()
