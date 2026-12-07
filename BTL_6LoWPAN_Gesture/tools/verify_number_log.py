#!/usr/bin/env python3
"""Check number-to-command integration in completed low-noise v3 Cooja logs."""
from __future__ import print_function
import glob,sys

def verify(path):
    gestures={}; sends={}; ack=set(); version=False; done=None
    op_for_number={1:2,2:1,3:3,4:4,5:5,6:6}
    with open(path,encoding='utf-8') as f:
        for line in f:
            k=line.find('BTL,')
            if k<0: continue
            a=line[k:].strip().split(',');kind=a[1]
            if kind=='INPUT': version=a[2]=='FLEXIBLE_V4' and a[3:5]==['64','10']
            elif kind=='GESTURE':
                trial,truth,pred,total,hold,held,released,reject,period,right,left=map(int,a[2:])
                assert truth==pred and 1<=pred<=6,('recognition',trial)
                assert total==pred==right+left and released==1 and reject==0
                assert 300000<=held*period<=2400000 and hold==held*period//1000
                assert 0<=right<=5 and 0<=left<=5
                gestures[trial]=pred
            elif kind=='SEND':
                seq,target,trial,op,arg=map(int,a[2:])
                pred=gestures[trial]
                assert op==op_for_number[pred],('wrong operation',trial,pred,op)
                assert arg==(20 if pred in [3,4] else 0)
                assert (seq,target) not in sends
                sends[(seq,target)]=(trial,target)
            elif kind=='ACK': ack.add((int(a[2]),int(a[3])))
            elif kind=='DONE': done=tuple(map(int,a[2:]))
    assert version and done and done[0]==len(gestures) and done[1]==len(sends)
    assert set(gestures.values())==set(range(1,7))
    assert set(sends)==ack,('unconfirmed or unexpected ACK',path)
    for trial,pred in gestures.items():
        targets=[target for t,target in sends.values() if t==trial]
        assert sorted(targets)==(list(range(3,8)) if pred==6 else [3+(trial//6)%5])
    print('NUMBER_MAPPING_PASS,{0},gestures={1},commands={2}'.format(path,len(gestures),len(sends)))

if __name__=='__main__':
    paths=[]
    for pattern in sys.argv[1:]: paths.extend(sorted(glob.glob(pattern)))
    if not paths: sys.exit('Usage: python3 tools/verify_number_log.py "results/numbers_v3/*.log"')
    for path in paths: verify(path)
