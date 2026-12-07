# -*- coding: utf-8 -*-
"""Webcam worker for Ubuntu's system Python 2.7/OpenCV 2.4. Stdout = frame JSON only."""
from __future__ import print_function
import argparse
import json
import os
import sys
import time
from collections import deque
import cv2
import numpy as np
from legacy_vision import boxes, constant, count_mask, foreground, frame_ok

LABELS={1:'ON',2:'OFF',3:'BRIGHT +',4:'BRIGHT -',5:'MODE',6:'GROUP TOGGLE'}
LINE=constant('LINE_AA','CV_AA',16)
FONT=constant('FONT_HERSHEY_SIMPLEX','CV_FONT_HERSHEY_SIMPLEX',0)

def text(img, s, xy, scale=.47, color=(240,240,240)):
    cv2.putText(img,s,xy,FONT,scale,color,1,LINE)


def emit(a,b,target,step):
    # Counts only, not anatomical finger IDs. Publisher maps counts to masks.
    sys.stdout.write(json.dumps({'a':a,'b':b,'target':target,'step':step})+'\n')
    sys.stdout.flush()


def status(runtime):
    try:
        with open(os.path.join(runtime,'status.json')) as f:
            data=json.load(f)
        age=time.time()*1000-float(data['timestamp_ms'])
        return data if -200<=age<=2000 else {}
    except (IOError,ValueError,TypeError,KeyError):
        return {}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--runtime',required=True)
    p.add_argument('--camera',type=int,default=0)
    p.add_argument('--width',type=int,default=640)
    p.add_argument('--height',type=int,default=480)
    p.add_argument('--fps',type=int,default=15)
    p.add_argument('--fourcc',choices=['MJPG','YUYV','AUTO'],default='MJPG')
    p.add_argument('--threshold',type=int,default=34)
    p.add_argument('--no-mirror',action='store_true')
    args=p.parse_args()
    if not 10<=args.threshold<=100 or min(args.width,args.height)<160 or args.fps<1:p.error('invalid capture settings')
    cap=cv2.VideoCapture(args.camera)
    if not cap.isOpened():sys.exit('Cannot open /dev/video%d; close guvcview/ffplay.'%args.camera)
    if args.fourcc!='AUTO':
        code=sum(ord(ch)<<(8*i) for i,ch in enumerate(args.fourcc))
        cap.set(constant('CAP_PROP_FOURCC','CV_CAP_PROP_FOURCC',6),code)
    cap.set(constant('CAP_PROP_FRAME_WIDTH','CV_CAP_PROP_FRAME_WIDTH',3),args.width)
    cap.set(constant('CAP_PROP_FRAME_HEIGHT','CV_CAP_PROP_FRAME_HEIGHT',4),args.height)
    cap.set(constant('CAP_PROP_FPS','CV_CAP_PROP_FPS',5),args.fps)
    bg=None; calibrating=0; samples=[]; enabled=False; target=0; step=20; histories=[deque(maxlen=5),deque(maxlen=5)]
    name='BTL Contiki 32-bit - webcam + IPv6'
    cv2.namedWindow(name,1)
    failures=0
    try:
        while True:
            ret,frame=cap.read()
            if not ret:
                failures+=1;enabled=False
                for h in histories:h.clear()
                if failures>=20:sys.exit('Camera returned no frames. Check USB/format.')
                if cv2.waitKey(30)&255 in (27,ord('q')):break
                continue
            failures=0
            if not args.no_mirror:frame=cv2.flip(frame,1)
            if frame.shape[1]!=640:
                frame=cv2.resize(frame,(640,int(round(frame.shape[0]*640./frame.shape[1]))))
            clean=frame_ok(frame)
            if bg is not None and frame.shape!=bg.shape:
                bg=None;enabled=False
            if calibrating:
                if clean:samples.append(frame.copy());calibrating-=1
                else:samples=[];calibrating=0;bg=None;enabled=False
                if calibrating==0 and samples:
                    bg=np.median(np.stack(samples,axis=0) if hasattr(np,'stack') else np.array(samples),axis=0).astype(np.uint8)
                    samples=[]
            counts=[];valid=clean and bg is not None and not calibrating
            if not clean:
                enabled=False
                for hist in histories:hist.clear()
            canvas=frame.copy()
            for i,(x1,y1,x2,y2) in enumerate(boxes(frame.shape[1],frame.shape[0])):
                col=(0,200,255)
                if valid:
                    mask=foreground(frame[y1:y2,x1:x2],bg[y1:y2,x1:x2],args.threshold)
                    ok,n,palm,tips,c=count_mask(mask)
                    if ok:
                        histories[i].append(n)
                        # Require at least 3 matching recent estimates before forwarding.
                        smooth=histories[i].count(n)>=3
                        counts.append(n if smooth else None)
                        col=(50,230,80) if smooth else (0,200,255)
                    else:
                        histories[i].clear();counts.append(None);col=(30,30,255)
                    roi=canvas[y1:y2,x1:x2]
                    if c is not None:cv2.drawContours(roi,[c],-1,col,2)
                    if palm:cv2.circle(roi,palm[:2],palm[2],(255,160,30),1)
                    for tip in tips:cv2.circle(roi,tip,5,(30,80,255),-1)
                else:
                    histories[i].clear();counts.append(None)
                cv2.rectangle(canvas,(x1,y1),(x2,y2),col,1)
                text(canvas,'Hand %s: %s'%('AB'[i],str(counts[i]) if counts[i] is not None else '?'),(x1+4,y1-5),.55,col)
            st=status(args.runtime)
            total=sum(counts) if all(n is not None for n in counts) else None
            # Do not publish fabricated zeros on unknown/invalid images or disabled mode.
            if enabled and total is not None:emit(counts[0],counts[1],target,step)
            h,w=canvas.shape[:2]
            out=np.zeros((h+118,w,3),np.uint8);out[:h,:w]=canvas
            text(out,'TOTAL: %s  |  %s'%(str(total) if total is not None else '?',LABELS.get(total,'NO COMMAND')),(10,h+20),.61,(80,230,170))
            mode='CAMERA FRAME CORRUPT - DISARMED' if not clean else ('CALIBRATING: keep both boxes empty' if calibrating else ('R: capture EMPTY background' if bg is None else ('LIVE INPUT' if enabled else 'PREVIEW ONLY - E to enable')))
            text(out,mode,(10,h+40),.49,(0,200,255))
            text(out,'COOJA: %s | Target: %s | Step: %d'%(st.get('state','not ready'), 'ALL 5' if target==0 else 'LIGHT %d'%(target-2),step),(10,h+59))
            res=st.get('result') or {}
            text(out,'ACK %s/%s | Hold 0.6s; fist/remove 0.35s'%(res.get('confirmed','-'),res.get('expected','-')),(10,h+77))
            text(out,'R: calibrate | E: enable/pause | A: all | Z X C V B: lights',(10,h+95),.42)
            text(out,'1-5: select individual lights | [ ]: step | Q: quit',(10,h+112),.42)
            cv2.imshow(name,out)
            key=cv2.waitKey(1)&255
            if key in (27,ord('q')):break
            if key==ord('r'):
                bg=None;samples=[];calibrating=12;enabled=False
                for hist in histories:hist.clear()
            elif key==ord('e') and bg is not None and clean and not calibrating:
                enabled=not enabled
                for hist in histories:hist.clear()
            elif key==ord('a'):target=0
            elif ord('1')<=key<=ord('5'):target=3+key-ord('1')
            elif chr(key) in 'zxcvb':target=3+'zxcvb'.index(chr(key))
            elif key==ord('['):step=max(1,step-5)
            elif key==ord(']'):step=min(100,step+5)
    finally:
        cap.release();cv2.destroyAllWindows()

if __name__=='__main__':main()
