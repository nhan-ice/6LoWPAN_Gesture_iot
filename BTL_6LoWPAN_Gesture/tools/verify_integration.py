#!/usr/bin/env python3
"""Strict check for the integrated text protocol; never accepts old BTL logs."""
from __future__ import print_function
import argparse
p=argparse.ArgumentParser()
p.add_argument('log');p.add_argument('--topology',choices=['1hop','multihop'],required=True)
a=p.parse_args()
with open(a.log,encoding='utf-8') as f: text=f.read()
assert 'BTL,TRANSPORT,CONTIKI3_TEXT_V1,CoAP,UDP,5683,/light/cmd' in text
assert 'SUMMARY,complete,true' in text and 'TEST OK' in text
assert 'confirmed_success_pct,100.000' in text and 'state_errors,0' in text
commands={};applied={};acked=set();hops=[];roles=set()
names={1:'OFF',2:'ON',3:'BRIGHT_UP',4:'BRIGHT_DOWN',5:'MODE',6:'GROUP_TOGGLE'}
for line in text.splitlines():
    k=line.find('BTL,')
    if k<0: continue
    v=line[k:].split(',');kind=v[1]
    assert kind not in ['FATAL','BAD_ACK','BAD_CMD','FAIL'],line
    if kind=='BOOT':roles.add(int(v[2]))
    if kind=='TX_TEXT':
        key=(int(v[2]),int(v[3]));fields=dict(x.split('=') for x in v[4].split('&'))
        assert int(fields['seq'])==key[0]
        commands[key]=fields
    if kind=='APPLY':
        key=(int(v[3]),int(v[2]));cmd=commands[key]
        assert int(cmd['trial'])==int(v[4]) and cmd['cmd']==names[int(v[5])]
        assert int(cmd['arg'])==int(v[6])
        applied[key]=tuple(map(int,v[10:13]));hops.append(int(v[13]))
    if kind=='ACK':
        key=(int(v[2]),int(v[3]));assert applied[key]==tuple(map(int,v[5:8]));acked.add(key)
assert len(commands)==50 and set(commands)==acked==set(applied)
assert set(range(1,8))<=roles
assert min(hops)>=1
if a.topology=='multihop': assert max(hops)>=3
print('INTEGRATION_PASS,commands={0},hops={1}..{2},topology={3}'.format(len(commands),min(hops),max(hops),a.topology))
