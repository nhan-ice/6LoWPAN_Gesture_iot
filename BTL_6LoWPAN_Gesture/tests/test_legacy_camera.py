#!/usr/bin/env python
# Synthetic shapes and actual mailbox schema only; no webcam accuracy claims.
from __future__ import print_function
import os,sys, tempfile, json, time, shutil
import cv2,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'camera'))
from legacy_vision import count_mask, frame_ok, foreground

def silhouette(bits):
    m=np.zeros((240,200),np.uint8)
    cv2.circle(m,(100,144),34,255,-1)
    cv2.rectangle(m,(85,144),(115,239),255,-1)
    for i,theta in enumerate(np.linspace(-70,70,5)):
        if bits&(1<<i):
            t=np.deg2rad(theta)
            pt=(int(100+69*np.sin(t)),int(144-69*np.cos(t)))
            cv2.line(m,(100,144),pt,255,12)
    return m

for bits in range(32):
    ok,n,_,_,_=count_mask(silhouette(bits))
    assert ok and n==bin(bits).count('1'), (bits,ok,n)
assert count_mask(np.zeros((240,200),np.uint8))[:2]==(True,0)
clipped=silhouette(31);clipped[:,0:30]=255
assert not count_mask(clipped)[0]
corrupt=np.zeros((240,320,3),np.uint8);corrupt[60:,:,1]=128
assert not frame_ok(corrupt)
bg=np.zeros((240,200,3),np.uint8)+30
frame=bg.copy();frame[silhouette(7)>0]=(100,140,200)
assert count_mask(foreground(frame,bg,34))[:2]==(True,3)
print('LEGACY_VISION_PASS: 32 stylized silhouettes, empty/clipped/corrupt frames; not real hand accuracy')
