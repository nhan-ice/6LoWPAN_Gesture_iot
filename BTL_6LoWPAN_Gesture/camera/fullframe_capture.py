# -*- coding: utf-8 -*-
"""Full-image MediaPipe model inference on system Python 2.7 / OpenCV 2.4.
Stdout contains only measured JSON; the Python 3.11 process owns the mailbox.
No fixed ROI, static-background calibration, or network bridge.
"""
from __future__ import print_function, division
import argparse
import json
import os
import sys
import time
import cv2
import numpy as np
from fullframe_vision import FullFrameDetector, annotate
from portable_tflite import backend
from vision import FingerTracker, finger_total

LABELS={1:'ON',2:'OFF',3:'BRIGHT +',4:'BRIGHT -',5:'MODE',6:'GROUP TOGGLE'}
MODEL=os.path.join(os.path.dirname(os.path.abspath(__file__)),'models','hand_landmarker.task')

def constant(name,old,default):
    return getattr(cv2,name,getattr(getattr(cv2,'cv',None),old,default))

def text(img,s,xy,scale=.47,color=(240,240,240)):
    cv2.putText(img,s,xy,constant('FONT_HERSHEY_SIMPLEX','CV_FONT_HERSHEY_SIMPLEX',0),scale,color,1,constant('LINE_AA','CV_AA',16))

def frame_ok(frame):
    # Only a coarse corruption guard (the green blocks observed in the old VM), not segmentation.
    if frame is None or len(frame.shape)!=3 or frame.shape[2]!=3:return False
    b,g,r=[x.astype(np.int16) for x in cv2.split(frame)]
    green=(g>70)&(g>1.8*(r+1))&(g>1.8*(b+1))&(abs(r-b)<18)
    return np.mean(green)<=.14 and np.std(frame[::8,::8])>4

def status(runtime):
    try:
        with open(os.path.join(runtime,'status.json')) as f:data=json.load(f)
        age=time.time()*1000-float(data['timestamp_ms'])
        return data if -200<=age<=2000 else {}
    except (IOError,ValueError,TypeError,KeyError):return {}

def emit(present,right,left,target,step,captured_ms):
    sys.stdout.write(json.dumps({'present':int(bool(present)), 'right':int(right),'left':int(left),
        'target':target,'step':step,'captured_ms':captured_ms})+'\n')
    sys.stdout.flush()

def infer(detector,tracker,frame):
    if not frame_ok(frame):
        tracker.reset()
        return None,None,'INVALID CAMERA FRAME'
    result,valid=detector.detect(frame)
    if not valid:
        tracker.reset()
        return result,None,'UNCERTAIN / CLIPPED HAND'
    present,right,left=tracker.read(result,float(frame.shape[1])/frame.shape[0])
    if result.hand_landmarks and not present:
        tracker.reset()
        return result,None,'INVALID LANDMARKS'
    return result,(present,right,left),''

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--runtime',required=True)
    p.add_argument('--camera',type=int,default=0)
    p.add_argument('--width',type=int,default=640)
    p.add_argument('--height',type=int,default=480)
    p.add_argument('--fps',type=int,default=15)
    p.add_argument('--fourcc',choices=['MJPG','YUYV','AUTO'],default='MJPG')
    p.add_argument('--no-mirror',action='store_true')
    p.add_argument('--image',help='Offline still image: reports count, never publishes')
    p.add_argument('--output',help='Annotated output image (only with --image)')
    p.add_argument('--detection-confidence',type=float,default=.60)
    p.add_argument('--presence-confidence',type=float,default=.60)
    args=p.parse_args()
    if min(args.width,args.height)<160 or args.fps<1:p.error('invalid capture settings')
    if not (.35<=args.detection_confidence<=.95 and .35<=args.presence_confidence<=.95):p.error('confidence must be in .35..95')
    if args.output and not args.image:p.error('--output requires --image')
    detector=FullFrameDetector(MODEL,args.detection_confidence,args.presence_confidence)
    tracker=FingerTracker()
    print('AI MODEL: MediaPipe Hand Landmarker (Palm + 21 landmarks); runtime: '+backend(),file=sys.stderr)
    if args.image:
        frame=cv2.imread(args.image)
        if frame is None:sys.exit('Cannot read image')
        start=time.time(); result,measurement,reason=infer(detector,tracker,frame)
        if result is not None:annotate(frame,result)
        if measurement is None:
            print('AI_IMAGE: uncertain - '+reason,file=sys.stderr)
        else:
            present,a,b=measurement
            print('AI_IMAGE: hands=%d total=%d mask_a=%d mask_b=%d inference_ms=%.1f'%(len(result.hand_landmarks),finger_total(a,b),a,b,(time.time()-start)*1000),file=sys.stderr)
        if args.output and not cv2.imwrite(args.output,frame):sys.exit('Cannot save annotated image')
        return 0 if measurement is not None else 2
    cap=cv2.VideoCapture(args.camera)
    if not cap.isOpened():sys.exit('Cannot open /dev/video%d; check VMware camera and close guvcview/ffplay.'%args.camera)
    if args.fourcc!='AUTO':
        code=sum(ord(ch)<<(8*i) for i,ch in enumerate(args.fourcc))
        cap.set(constant('CAP_PROP_FOURCC','CV_CAP_PROP_FOURCC',6),code)
    cap.set(constant('CAP_PROP_FRAME_WIDTH','CV_CAP_PROP_FRAME_WIDTH',3),args.width)
    cap.set(constant('CAP_PROP_FRAME_HEIGHT','CV_CAP_PROP_FRAME_HEIGHT',4),args.height)
    cap.set(constant('CAP_PROP_FPS','CV_CAP_PROP_FPS',5),args.fps)
    # Some OpenCV 2.4 drivers do not support buffersize; ignore if unavailable.
    if hasattr(cv2,'CAP_PROP_BUFFERSIZE'):
        cap.set(cv2.CAP_PROP_BUFFERSIZE,1)
    enabled=False; target=0; step=20; failures=0; last_sample=0
    name='BTL - MediaPipe AI model - webcam + IPv6 (32-bit)'
    cv2.namedWindow(name,1)
    try:
        while True:
            ret,frame=cap.read(); captured_ms=int(time.time()*1000)
            if not ret:
                failures+=1;tracker.reset();enabled=False
                if failures>=20:sys.exit('Camera returned no frames. Check USB/format.')
                if cv2.waitKey(30)&255 in (27,ord('q')):break
                continue
            failures=0
            if not args.no_mirror:frame=cv2.flip(frame,1)
            # Preserve the full camera view and aspect ratio (no cropping into fixed boxes).
            if frame.shape[1]>640:
                frame=cv2.resize(frame,(640,int(round(frame.shape[0]*640./frame.shape[1]))))
            result,measurement,reason=infer(detector,tracker,frame)
            elapsed=max(1,int(time.time()*1000)-captured_ms)
            cadence=int(time.time()*1000)-last_sample if last_sample else 0
            last_sample=int(time.time()*1000)
            if result is not None:annotate(frame,result)
            st=status(args.runtime)
            counts=None if measurement is None else [bin(m).count('1') for m in measurement[1:]]
            total=sum(counts) if counts is not None else None
            # The firmware treats >500ms gaps as outages. Do not replay stale observations.
            fresh=elapsed<=450
            if reason=='INVALID CAMERA FRAME':enabled=False
            if enabled and measurement is not None and fresh:
                emit(measurement[0],measurement[1],measurement[2],target,step,captured_ms)
            h,w=frame.shape[:2]
            canvas=np.zeros((h+142,max(640,w),3),np.uint8);canvas[:h,:w]=frame
            text(canvas,'TOTAL: %s  |  %s'%('?' if total is None else total,LABELS.get(total,'NO COMMAND')),(10,h+22),.72,(80,230,170))
            text(canvas,'Hand A: %s  Hand B: %s | MediaPipe AI model'%((counts[0],counts[1]) if counts is not None else ('?','?')),(10,h+43),.49)
            mode=reason or ('LIVE - SLOW INFERENCE: no stale input' if enabled and not fresh else ('LIVE INPUT' if enabled else 'PREVIEW - E to enable'))
            text(canvas,mode,(10,h+62),.50,(0,200,255))
            text(canvas,'COOJA: %s | Target: %s | Step: %d'%(st.get('state','not ready'),'ALL 5' if target==0 else 'LIGHT %d'%(target-2),step),(10,h+81))
            res=st.get('result') or {}
            text(canvas,'ACK %s/%s | AI %dms | gap %dms'%(res.get('confirmed','-'),res.get('expected','-'),elapsed,cadence),(10,h+100))
            text(canvas,'E: enable/pause | A: all | Z X C V B / 1-5: lights',(10,h+119),.44)
            text(canvas,'[ ]: step | Q/Esc: quit | hold 0.6s; release 0.35s',(10,h+136),.44)
            cv2.imshow(name,canvas)
            key=cv2.waitKey(1)&255
            if key in (27,ord('q')):break
            if key==ord('e') and reason!='INVALID CAMERA FRAME':
                enabled=not enabled;tracker.reset()
            elif key==ord('a'):target=0
            elif ord('1')<=key<=ord('5'):target=3+key-ord('1')
            elif chr(key) in 'zxcvb':target=3+'zxcvb'.index(chr(key))
            elif key==ord('['):step=max(1,step-5)
            elif key==ord(']'):step=min(100,step+5)
    finally:
        cap.release();cv2.destroyAllWindows()
    return 0

if __name__=='__main__':sys.exit(main())
