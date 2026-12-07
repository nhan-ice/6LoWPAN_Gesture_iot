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
from latency_view import latency_lines
from cooja_view import CoojaView
from window_layout import WindowLayout, open_camera_window, camera_canvas

LABELS={1:'ON',2:'OFF',3:'BRIGHT +',4:'BRIGHT -',5:'MODE',6:'GROUP TOGGLE'}
MODEL=os.path.join(os.path.dirname(os.path.abspath(__file__)),'models','hand_landmarker.task')

def constant(name,old,default):
    return getattr(cv2,name,getattr(getattr(cv2,'cv',None),old,default))

def text(img,s,xy,scale=.47,color=(240,240,240)):
    cv2.putText(img,s,xy,constant('FONT_HERSHEY_SIMPLEX','CV_FONT_HERSHEY_SIMPLEX',0),scale,color,1,constant('LINE_AA','CV_AA',16))

def frame_ok(frame):
    # Only a coarse corruption guard (the green blocks observed in the old VM), not segmentation.
    if frame is None or len(frame.shape)!=3 or frame.shape[2]!=3:return False
    sample=frame[::4,::4]
    b,g,r=[x.astype(np.int16) for x in cv2.split(sample)]
    green=(g>70)&(g>1.8*(r+1))&(g>1.8*(b+1))&(abs(r-b)<18)
    return np.mean(green)<=.14 and np.std(sample[::2,::2])>4

def status(runtime):
    try:
        with open(os.path.join(runtime,'status.json')) as f:data=json.load(f)
        age=time.time()*1000-float(data['timestamp_ms'])
        return data if -200<=age<=2000 else {}
    except (IOError,ValueError,TypeError,KeyError):return {}

def emit(present,right,left,target,step,captured_ms,recognized_ms):
    sys.stdout.write(json.dumps({'present':int(bool(present)), 'right':int(right),'left':int(left),
        'target':target,'step':step,'captured_ms':captured_ms,'recognized_ms':recognized_ms,
        'ai_ms':max(0,recognized_ms-captured_ms)})+'\n')
    sys.stdout.flush()

def infer(detector,tracker,frame):
    if not frame_ok(frame):
        tracker.reset()
        detector.reset()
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

def open_camera(index,attempts=4,pause=.5):
    """Give VMware USB forwarding a brief chance to expose /dev/videoN."""
    for attempt in range(attempts):
        cap=cv2.VideoCapture(index)
        if cap.isOpened():return cap
        cap.release()
        if attempt+1<attempts:time.sleep(pause)
    return None


def configure_camera(cap,width,height,fps,fourcc):
    # The IoT Demo OpenCV 2.4 V4L wrapper prints HIGHGUI ERROR for properties
    # 6 (FOURCC) and 38 (buffer size), even though the webcam is working.
    legacy=str(getattr(cv2,'__version__','')).startswith('2.')
    if fourcc!='AUTO' and not legacy:
        code=sum(ord(ch)<<(8*i) for i,ch in enumerate(fourcc))
        cap.set(constant('CAP_PROP_FOURCC','CV_CAP_PROP_FOURCC',6),code)
    cap.set(constant('CAP_PROP_FRAME_WIDTH','CV_CAP_PROP_FRAME_WIDTH',3),width)
    cap.set(constant('CAP_PROP_FRAME_HEIGHT','CV_CAP_PROP_FRAME_HEIGHT',4),height)
    cap.set(constant('CAP_PROP_FPS','CV_CAP_PROP_FPS',5),fps)
    if not legacy:
        cap.set(constant('CAP_PROP_BUFFERSIZE','CV_CAP_PROP_BUFFERSIZE',38),1)
    elif fourcc!='AUTO':
        print('Camera: OpenCV 2.4 uses the webcam default pixel format; FOURCC setting is unsupported.',file=sys.stderr)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--runtime',required=True)
    p.add_argument('--camera',type=int,default=0)
    p.add_argument('--width',type=int,default=640)
    p.add_argument('--height',type=int,default=480)
    p.add_argument('--fps',type=int,default=15)
    p.add_argument('--fourcc',choices=['MJPG','YUYV','AUTO'],default='AUTO')
    p.add_argument('--no-mirror',action='store_true')
    p.add_argument('--ui',choices=['cooja','separate'],default='cooja',
                   help='Large camera preview above the lights in one report window (default), or a separate camera window')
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
    cap=open_camera(args.camera)
    if cap is None:sys.exit('Cannot open /dev/video%d after retry; connect the webcam to VMware and close guvcview/ffplay or the previous camera process.'%args.camera)
    configure_camera(cap,args.width,args.height,args.fps,args.fourcc)
    enabled=False; target=0; step=20; failures=0; last_sample=0
    name='BTL - MediaPipe AI model - webcam + IPv6 (32-bit)'
    # The presentation mailbox carries preview pixels and controls separately
    # from the measured recognition signal. A separate camera remains optional.
    view=CoojaView(args.runtime,cv2)
    layout=WindowLayout()
    if args.ui=='separate':open_camera_window(cv2,name)
    try:
        while True:
            ret,frame=cap.read(); captured_ms=int(time.time()*1000)
            if not ret:
                failures+=1;tracker.reset();detector.reset();enabled=False
                if failures>=20:sys.exit('Camera returned no frames. Check USB/format.')
                st=status(args.runtime)
                view.update(None,{'ui':args.ui,'enabled':False,'mode':'CAMERA FRAME ERROR','target':target,
                    'step':step,'present':None,'right':None,'left':None,'count_a':None,
                    'count_b':None,'total':None,'ai_ms':None},st)
                if args.ui=='cooja':
                    key=view.key(st);time.sleep(.03)
                else:
                    layout.apply(cv2,name,st)
                    key=cv2.waitKey(30)&255
                if key in (27,ord('q')):break
                continue
            failures=0
            if not args.no_mirror:frame=cv2.flip(frame,1)
            # Preserve the full camera view and aspect ratio (no cropping into fixed boxes).
            if frame.shape[1]>640:
                frame=cv2.resize(frame,(640,int(round(frame.shape[0]*640./frame.shape[1]))))
            result,measurement,reason=infer(detector,tracker,frame)
            recognized_ms=int(time.time()*1000)
            elapsed=max(1,recognized_ms-captured_ms)
            cadence=int(time.time()*1000)-last_sample if last_sample else 0
            last_sample=int(time.time()*1000)
            st=status(args.runtime)
            counts=None if measurement is None else [bin(m).count('1') for m in measurement[1:]]
            total=sum(counts) if counts is not None else None
            # A 32-bit VM may need more than 450 ms for the first palm scan.
            # The bridge still requires a fresh recognition timestamp.
            fresh=elapsed<=900
            if reason=='INVALID CAMERA FRAME':enabled=False
            if enabled and measurement is not None and fresh:
                emit(measurement[0],measurement[1],measurement[2],target,step,captured_ms,recognized_ms)
            # Preview work starts after the recognition signal is emitted.
            if result is not None:annotate(frame,result)
            mode=reason or ('LIVE - SLOW INFERENCE: no stale input' if enabled and not fresh else ('LIVE INPUT' if enabled else 'PREVIEW - E to enable'))
            view.update(frame if args.ui=='cooja' else None,{'ui':args.ui,'enabled':enabled,'mode':mode,'target':target,'step':step,
                'present':None if measurement is None else int(bool(measurement[0])),
                'right':None if measurement is None else int(measurement[1]),
                'left':None if measurement is None else int(measurement[2]),
                'count_a':None if counts is None else counts[0],
                'count_b':None if counts is None else counts[1],
                'total':total,'ai_ms':elapsed,'recognized_ms':recognized_ms},st)
            key=view.key(st) if args.ui=='cooja' else show_separate(frame,st,counts,total,mode,target,step,elapsed,cadence,name,layout)
            if key in (27,ord('q')):break
            if key==ord('e') and reason!='INVALID CAMERA FRAME':
                enabled=not enabled;tracker.reset()
            elif key==ord('a'):target=0
            elif ord('1')<=key<=ord('5'):target=3+key-ord('1')
            elif key>=0 and chr(key) in 'zxcvb':target=3+'zxcvb'.index(chr(key))
            elif key==ord('['):step=max(1,step-5)
            elif key==ord(']'):step=min(100,step+5)
    finally:
        cap.release()
        view.close()
        if args.ui=='separate':cv2.destroyAllWindows()
    return 0


def show_separate(frame,st,counts,total,mode,target,step,elapsed,cadence,name,layout):
    """The camera window contains the full image and its recognition controls."""
    res=st.get('result') or {}
    a,b=(counts[0],counts[1]) if counts is not None else ('?','?')
    lines=[('%s + %s = %s | %s'%(a,b,'?' if total is None else total,LABELS.get(total,'NO COMMAND')),(80,230,170),.66),
        ('Hand A: %s | Hand B: %s | AI %dms'%(a,b,elapsed),(230,230,230),.44),
        (mode,(0,200,255),.44),
        ('COOJA: %s | %s | Step: %d'%(st.get('state','not ready'),'ALL 5' if target==0 else 'LIGHT %d'%(target-2),step),(230,230,230),.44),
        ('Last G%s ACK %s/%s | gap %dms'%(res.get('number','-'),res.get('confirmed','-'),res.get('expected','-'),cadence),(230,230,230),.44),
        ('E: send/pause | A: all | 1-5: light',(230,230,230),.44),
        ('[ ]: step | Q/Esc: quit | hold 0.25s',(230,230,230),.44)]
    canvas=camera_canvas(cv2,np,frame,lines,layout.apply(cv2,name,st))
    cv2.imshow(name,canvas)
    return cv2.waitKey(1)&255

if __name__=='__main__':sys.exit(main())
