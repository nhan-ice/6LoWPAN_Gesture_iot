# -*- coding: utf-8 -*-
"""OpenCV 2.4 compatible read-only dashboard. No commands or fabricated ACKs."""
from __future__ import print_function, division
import cv2
import numpy as np

BG=(25,28,36); CARD=(43,48,61); MUTED=(175,184,195); WHITE=(242,245,250)
GREEN=(95,220,110); AMBER=(65,190,255); RED=(75,95,255); GRAY=(125,136,149)
MODE={0:'RED',1:'GREEN',2:'BLINK'}
COMMAND={1:'ON',2:'OFF',3:'BRIGHT +',4:'BRIGHT -',5:'MODE',6:'GROUP TOGGLE'}
AA=getattr(cv2,'LINE_AA',getattr(getattr(cv2,'cv',None),'CV_AA',16))
FONT=getattr(cv2,'FONT_HERSHEY_SIMPLEX',0)

def put(img,text,x,y,scale=.5,color=WHITE,weight=1):
    cv2.putText(img,str(text),(x,y),FONT,scale,color,weight,AA)

def rect(img,x,y,w,h,c):cv2.rectangle(img,(x,y),(x+w-1,y+h-1),c,-1)

def lamp_view(l):
    if l.get('on') not in (0,1) or l.get('brightness') is None:
        state='UNKNOWN'
    elif l['on']==0:state='OFF'
    elif l['brightness']==0:state='ON / DARK'
    else:state='ON'
    delivery=l.get('delivery','BOOT' if l.get('source')=='BOOT' else 'NO DATA')
    return state,delivery

def render_dashboard(status,counts=None,elapsed=0,enabled=False):
    w,h=960,396
    img=np.zeros((h,w,3),np.uint8);img[:]=BG
    put(img,'BTL  |  IPv6 / CoAP / 6LoWPAN',20,30,.76,WHITE,2)
    connection=status.get('state','DISCONNECTED').upper()
    put(img,connection,750,30,.62,GREEN if connection=='READY' else AMBER,2)
    calc='? + ? = ?' if counts is None else '%s + %s = %s'%(counts[0],counts[1],sum(counts))
    put(img,'Camera: '+calc,20,65,.72,GREEN,2)
    put(img,('LIVE' if enabled else 'PREVIEW')+' | AI %d ms'%elapsed,610,65,.54,MUTED)
    obs=status.get('observation') or {}
    received='no fresh input' if not status.get('input_fresh') or not obs.get('valid') else '%s + %s = %s'%(obs.get('a'),obs.get('b'),obs.get('total'))
    put(img,'Edge ID 2 input: '+received,20,91,.55,MUTED)
    put(img,'Root ID 1: RPL',750,91,.48,MUTED)
    a=status.get('active') or {};r=status.get('result') or status.get('last_result') or {}
    if a:summary='SENDING G%s (%s) ...'%(a.get('number','?'),COMMAND.get(a.get('number'),'UNKNOWN'))
    elif r:summary='LAST G%s %s  |  ACK %s/%s'%(r.get('number','?'),COMMAND.get(r.get('number'),'UNKNOWN'),r.get('confirmed','-'),r.get('expected','-'))
    else:summary='No completed gesture yet'
    put(img,summary,20,123,.64,AMBER if a else (GREEN if r and r.get('confirmed')==r.get('expected') else WHITE),2)
    for i in range(5):
        n=i+3;x=16+i*188;y=140;cw=176;ch=184
        l=(status.get('lamps') or {}).get(str(n),{})
        state,delivery=lamp_view(l)
        color=GREEN if delivery=='ACK' else RED if delivery=='NO ACK' else AMBER if delivery in ('QUEUED','SENT','APPLIED') else GRAY
        rect(img,x,y,cw,ch,CARD);rect(img,x,y,cw,5,color)
        put(img,'LIGHT %d | ID %d'%(i+1,n),x+10,y+24,.48,WHITE,1)
        on=state=='ON';bright=l.get('brightness');mode=l.get('mode')
        bulb=(GRAY if not on else (85,85,235) if mode==0 else (90,215,90) if mode==1 else (70,225,255))
        cv2.circle(img,(x+28,y+54),16,bulb,-1,AA)
        if on:cv2.circle(img,(x+28,y+54),19,bulb,2,AA)
        put(img,state,x+50,y+61,.58 if len(state)<8 else .43,WHITE,2)
        put(img,'Level: %s'%('--' if bright is None else '%d%%'%bright),x+10,y+85,.52)
        rect(img,x+10,y+93,cw-20,8,(70,77,89))
        if bright is not None and bright>0:rect(img,x+10,y+93,int((cw-20)*max(0,min(100,bright))/100),8,bulb)
        put(img,'Mode: '+MODE.get(mode,'--'),x+10,y+119,.48,MUTED)
        put(img,delivery,x+10,y+144,.63,color,2)
        hops=l.get('hops');delay=l.get('latency_ms')
        put(img,'Hop %s | %s ms'%('--' if hops is None else hops,'--' if delay is None else '%.0f'%delay),x+10,y+164,.42,MUTED)
        if delivery in ('QUEUED','SENT','APPLIED','NO ACK') and l.get('source')=='ACK':
            put(img,'state = last ACK',x+10,y+179,.35,AMBER)
        elif l.get('source')=='BOOT':put(img,'state = boot report',x+10,y+179,.35,MUTED)
    m=status.get('metrics') or {}; sent=m.get('commands',0); ack=m.get('acks',0);fail=m.get('failures',0)
    put(img,'Session: %s commands | %s ACK | %s failed | %s completed gestures'%(sent,ack,fail,m.get('gestures',0)),20,350,.53,WHITE)
    put(img,'ACK rate (completed): '+('%.1f%%'%(100.*ack/(ack+fail)) if ack+fail else '--')+'   |   Hop/RTT: measured simulation time',20,377,.46,MUTED)
    return img
