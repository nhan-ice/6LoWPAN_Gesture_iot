#!/usr/bin/env python3
"""Flexible 0..10 finger counter; only stable totals 1..6 control the BTL.
Run camera and Cooja on the same Linux VM. Video/headless mode is offline only.
"""
import argparse
import csv
from pathlib import Path
import sys
import time
from vision import FingerTracker,draw_hands,finger_total,open_detector
from local_io import read_status,publish
from latency_view import latency_lines
from cooja_view import CoojaView
from window_layout import WindowLayout, open_camera_window, camera_canvas

LABELS={1:'ON',2:'OFF',3:'BRIGHT +',4:'BRIGHT -',5:'MODE',6:'GROUP TOGGLE'}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--camera',type=int,default=0)
    p.add_argument('--video',type=Path,help='Offline reference video; never controls Cooja')
    p.add_argument('--runtime',type=Path,default=Path(__file__).resolve().parent.parent/'runtime')
    p.add_argument('--headless',action='store_true')
    p.add_argument('--csv',type=Path)
    p.add_argument('--max-frames',type=int,default=0)
    p.add_argument('--stride',type=int,default=1,help='Process every Nth video frame (offline)')
    p.add_argument('--crop',type=int,nargs=4,metavar=('X','Y','W','H'),help='Offline video region')
    p.add_argument('--output-video',type=Path,help='Annotated offline video, optional')
    p.add_argument('--no-mirror',action='store_true')
    p.add_argument('--ui',choices=['cooja','separate'],default='cooja',
                   help='Large camera preview above the lights in one report window (default), or a separate camera window')
    args=p.parse_args()
    if args.stride<1:p.error('--stride must be positive')
    if args.headless and not args.video:p.error('--headless is for offline video only')
    if args.crop and not args.video:p.error('--crop is for offline video only')
    if args.output_video and not args.video:p.error('--output-video is offline only')
    try:
        import cv2
        import mediapipe as mp
        import numpy as np
    except ImportError as e:
        sys.exit('Install camera/requirements.txt in a Python 3.11/3.12 virtual environment: '+str(e))
    source=str(args.video) if args.video else args.camera
    cap=cv2.VideoCapture(source)
    if not cap.isOpened():sys.exit('Cannot open video/webcam. For a VM, pass the webcam USB device to Linux; check /dev/video*.')
    if not args.video:
        cap.set(cv2.CAP_PROP_FRAME_WIDTH,960);cap.set(cv2.CAP_PROP_FRAME_HEIGHT,540)
        cap.set(cv2.CAP_PROP_BUFFERSIZE,1)
    fps=cap.get(cv2.CAP_PROP_FPS) or 30
    tracker=FingerTracker();model=Path(__file__).parent/'models/hand_landmarker.task'
    target=0;step=20;index=0;processed=0;publish_id=0;stamp=-1;started=time.monotonic();writer=None
    enabled=True
    view=CoojaView(args.runtime,cv2) if not args.video else None
    layout=WindowLayout()
    name='BTL - Flexible Fingers - Local Linux'
    if not args.video and args.ui=='separate':open_camera_window(cv2,name)
    file=None;table=None
    if args.csv:
        args.csv.parent.mkdir(parents=True,exist_ok=True);file=args.csv.open('w',newline='',encoding='utf-8')
        table=csv.writer(file);table.writerow(['frame','video_ms','hands','mask_a','mask_b','count_a','count_b','total','command_candidate'])
    try:
        with open_detector(model) as detector:
            while True:
                ret,frame=cap.read()
                if not ret:break
                current=index;index+=1
                if args.video and current%args.stride:continue
                if args.crop:
                    x,y,w,h=args.crop
                    if min(x,y)<0 or min(w,h)<=0 or x+w>frame.shape[1] or y+h>frame.shape[0]:raise ValueError('Crop outside frame')
                    frame=frame[y:y+h,x:x+w].copy()
                if not args.video and not args.no_mirror:frame=cv2.flip(frame,1)
                if frame.shape[1]>960:
                    frame=cv2.resize(frame,(960,round(frame.shape[0]*960/frame.shape[1])))
                raw_stamp=current*1000/fps if args.video else (time.monotonic()-started)*1000
                stamp=max(stamp+1,int(raw_stamp))
                inference_started=time.monotonic()
                rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
                result=detector.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(rgb)),stamp)
                present,right,left=tracker.read(result,frame.shape[1]/frame.shape[0])
                recognized_ms=int(time.time()*1000)
                ai_ms=max(0,int(round((time.monotonic()-inference_started)*1000)))
                total=finger_total(right,left);candidate=total if 1<=total<=6 else 0
                state=None if args.video else read_status(args.runtime)
                if not args.video:
                    publish_id=max(publish_id+1,int((state or {}).get('last_frame',-1))+1)
                    if enabled:
                        publish(args.runtime,state,publish_id,present,right,left,target,step,recognized_ms=recognized_ms,ai_ms=ai_ms)
                if table:table.writerow([current,stamp,len(result.hand_landmarks),right,left,right.bit_count(),left.bit_count(),total,candidate])
                draw_hands(frame,result)
                if view:
                    mode='LIVE INPUT' if enabled else 'PREVIEW - E to enable'
                    view.update(frame if args.ui=='cooja' else None,{'ui':args.ui,'enabled':enabled,'mode':mode,
                        'target':target,'step':step,'present':int(bool(present)),
                        'right':right,'left':left,'count_a':right.bit_count(),'count_b':left.bit_count(),
                        'total':total,'ai_ms':ai_ms,'recognized_ms':recognized_ms},state)
                    current=state or {};res=current.get('result') or {}
                    lines=[('%s + %s = %s | %s'%(right.bit_count(),left.bit_count(),total,LABELS.get(total,'NO COMMAND')),(80,230,170),.66),
                        ('Hand A: %s | Hand B: %s | AI %dms'%(right.bit_count(),left.bit_count(),ai_ms),(230,230,230),.44),
                        (mode,(0,200,255),.44),
                        ('COOJA: %s | %s | Step: %d'%(current.get('state','not ready'),'ALL 5' if target==0 else 'LIGHT %d'%(target-2),step),(230,230,230),.44),
                        ('Last G%s ACK %s/%s'%(res.get('number','-'),res.get('confirmed','-'),res.get('expected','-')),(230,230,230),.44),
                        ('E: send/pause | A: all | 1-5: light',(230,230,230),.44),
                        ('[ ]: step | Q/Esc: quit | hold 0.25s',(230,230,230),.44)]
                    if args.ui=='cooja':
                        key=view.key(state)
                    else:
                        canvas=camera_canvas(cv2,np,frame,lines,layout.apply(cv2,name,current))
                        cv2.imshow(name,canvas)
                        key=cv2.waitKey(1)&255
                    if key in (ord('q'),27):break
                    if key==ord('e'):enabled=not enabled
                    elif key==ord('a'):target=0
                    elif ord('1')<=key<=ord('5'):target=3+key-ord('1')
                    elif key>=0 and chr(key) in 'zxcvb':target=3+'zxcvb'.index(chr(key))
                    elif key==ord('['):step=max(1,step-5)
                    elif key==ord(']'):step=min(100,step+5)
                    processed+=1
                    if args.max_frames and processed>=args.max_frames:break
                    continue
                height=max(540 if args.video else 780,frame.shape[0]);canvas=np.zeros((height,frame.shape[1]+350,3),np.uint8)
                canvas[:frame.shape[0],:frame.shape[1]]=frame
                x=frame.shape[1]+18
                lines=[('FINGER COUNT',(255,255,255),.8),('TOTAL: '+str(total),(40,235,170),1.25),
                    ('Hand A: '+str(right.bit_count())+'   Hand B: '+str(left.bit_count()),(230,230,230),.65),
                    ('Candidate: '+LABELS.get(candidate,'NO COMMAND'),(120,210,255),.62),
                    ('Any fingers / either hand',(210,210,210),.6),
                    ('6 = 5+1 / 4+2 / 3+3',(210,210,210),.6),
                    ('Target: '+('ALL 5' if target==0 else 'LIGHT '+str(target-2)),(210,210,210),.62),
                    ('Step: '+str(step),(210,210,210),.62)]
                mode='OFFLINE VIDEO' if args.video else ('COOJA: '+state['state'].upper() if state else 'PREVIEW - COOJA NOT READY')
                lines += [(mode,(80,200,255),.55)]
                if state and state.get('result'):
                    r=state['result'];lines += [('G'+str(r['number'])+' ACK '+str(r['confirmed'])+'/'+str(r['expected']),(80,240,100),.65)]
                lines += [('Hold 0.25 s to send once',(200,200,200),.57),('Fist 0.20 s to repeat',(200,200,200),.57),
                          ('A: all | Z X C V B: light 1-5',(200,200,200),.51),('[ ]: step | Q: quit',(200,200,200),.57)]
                if not args.video:
                    lines += [(line,(80,220,255),.43) for line in latency_lines(state)]
                y=35
                for text,color,scale in lines:
                    cv2.putText(canvas,text,(x,y),cv2.FONT_HERSHEY_SIMPLEX,scale,color,2,cv2.LINE_AA);y+=35
                if args.output_video:
                    if writer is None:
                        args.output_video.parent.mkdir(parents=True,exist_ok=True)
                        writer=cv2.VideoWriter(str(args.output_video),cv2.VideoWriter_fourcc(*'mp4v'),fps/args.stride,(canvas.shape[1],canvas.shape[0]))
                        if not writer.isOpened():raise RuntimeError('Cannot create annotated video')
                    writer.write(canvas)
                if not args.headless:
                    cv2.imshow('BTL - Flexible Fingers - Local Linux',canvas)
                    key=cv2.waitKey(max(1,int(1000/fps)) if args.video else 1)&0xff
                    if key in (ord('q'),27):break
                    if key==ord('e') and not args.video:enabled=not enabled
                    if key==ord('a'):target=0
                    if chr(key) in 'zxcvb':target=3+'zxcvb'.index(chr(key))
                    if key==ord('['):step=max(1,step-5)
                    if key==ord(']'):step=min(100,step+5)
                processed+=1
                if args.max_frames and processed>=args.max_frames:break
    finally:
        cap.release()
        if writer:writer.release()
        if file:file.close()
        if view:view.close()
        if not args.headless and (args.video or args.ui=='separate'):cv2.destroyAllWindows()
    print('Processed',processed,'frames;', 'offline video, no control output' if args.video else 'local camera session ended')
if __name__=='__main__':main()
