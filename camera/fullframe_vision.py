# -*- coding: utf-8 -*-
"""Full-frame palm detection + 21 hand landmarks on legacy Linux.
Uses original bundled hand_landmarker.task with a NumPy CPU evaluator.
Palm anchors/ROI geometry follow MediaPipe hand_detector_graph.cc.
"""
from __future__ import division
import hashlib
import math
import zipfile
import numpy as np
import cv2
from portable_tflite import Model

def cvconst(name,old,value):
    return getattr(cv2,name,getattr(getattr(cv2,'cv',None),old,value))

LINEAR=cvconst('INTER_LINEAR','CV_INTER_LINEAR',1)
INVERSE=cvconst('WARP_INVERSE_MAP','CV_WARP_INVERSE_MAP',16)
from vision import CONNECTIONS

TASK_SHA256='fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1'

class Point(object):
    def __init__(self,x,y,z): self.x,self.y,self.z=map(float,(x,y,z))

class Result(object):
    def __init__(self): self.hand_landmarks=[];self.hand_world_landmarks=[]


def anchors():
    # Four SSD layers with strides 8,16,16,16; 2 anchors per layer per cell.
    return np.array([((x+.5)/n,(y+.5)/n) for n,k in ((24,2),(12,6))
                     for y in range(n) for x in range(n) for _ in range(k)],np.float32)

ANCHORS=anchors()


def iou(box, others):
    tl=np.maximum(box[:2],others[:,:2]);br=np.minimum(box[2:],others[:,2:]);wh=np.maximum(br-tl,0)
    inter=wh[:,0]*wh[:,1]; area=np.prod(box[2:]-box[:2]); area2=np.prod(others[:,2:]-others[:,:2],axis=1)
    return inter/np.maximum(area+area2-inter,1e-9)


def palm_detections(raw,scores,minimum=.60):
    raw=raw.reshape(2016,18); scores=1/(1+np.exp(-np.clip(scores.reshape(-1),-80,80)))
    center=raw[:,:2]/192.+ANCHORS; half=raw[:,2:4]/384.
    boxes=np.concatenate((center-half,center+half),axis=1)
    points=raw[:,4:].reshape(-1,7,2)/192.+ANCHORS[:,None,:]
    ids=np.where((scores>=minimum)&(half[:,0]>0)&(half[:,1]>0))[0]
    ids=ids[np.argsort(scores[ids])[::-1]]; out=[]
    while len(ids) and len(out)<4:
        top=ids[0]; same=iou(boxes[top],boxes[ids])>.3
        group=ids[same]; weight=scores[group];weight=weight/weight.sum()
        out.append((np.sum(boxes[group]*weight[:,None],axis=0),np.sum(points[group]*weight[:,None,None],axis=0),float(scores[top])))
        ids=ids[~same]
    return out


def tensor(image, size):
    return cv2.cvtColor(image,cv2.COLOR_BGR2RGB).astype(np.float32).reshape(1,size,size,3)/255.


def make_rect(box, pts):
    center=(box[:2]+box[2:])/2.
    axis=pts[2]-pts[0]; norm=np.linalg.norm(axis)
    if norm<2: return None
    up=axis/norm; right=np.array([-up[1],up[0]],np.float32)
    wh=box[2:]-box[:2]
    center=center+up*wh[1]*.5
    return (center,right,up,float(max(wh)*2.6))


def transform(rect, size):
    center,right,up,side=rect
    # Maps tensor pixel locations back to source, with y pointing opposite up.
    return np.array([[right[0]*side/size,-up[0]*side/size,center[0]+(up[0]-right[0])*side*.5],
                     [right[1]*side/size,-up[1]*side/size,center[1]+(up[1]-right[1])*side*.5]],np.float32)


class FullFrameDetector(object):
    def __init__(self, task, threshold=.60, presence=.60):
        with open(task,'rb') as f: digest=hashlib.sha256(f.read()).hexdigest()
        if digest!=TASK_SHA256: raise ValueError('Bundled hand_landmarker.task checksum mismatch')
        with zipfile.ZipFile(task) as f:
            self.palm=Model(f.read('hand_detector.tflite')); self.landmark=Model(f.read('hand_landmarks_detector.tflite'))
        self.threshold=threshold;self.presence=presence
        self.tracks=[];self.frame_index=0

    def reset(self):
        self.tracks=[]

    def _landmarks_at(self,image,rect):
        h,w=image.shape[:2];affine=transform(rect,224)
        roi=cv2.warpAffine(image,affine,(224,224),flags=LINEAR|INVERSE)
        landmarks,presence,handedness,world=self.landmark.run(tensor(roi,224))
        if float(presence[0,0])<self.presence:return None
        lm=landmarks.reshape(21,3);xy=np.dot(lm[:,:2],affine[:,:2].T)+affine[:,2]
        if not np.isfinite(xy).all() or not np.isfinite(world).all():return None
        # Never turn clipped or uncertain fingertips into a smaller finger count.
        if np.any(xy[:,0]<0) or np.any(xy[:,0]>=w) or np.any(xy[:,1]<0) or np.any(xy[:,1]>=h):return None
        hand=[Point(x/w,y/h,z*rect[3]/(224.*w*.4)) for (x,y),z in zip(xy,lm[:,2])]
        return hand,[Point(*p) for p in world.reshape(21,3)],xy

    def _next_rect(self,xy,previous,image):
        h,w=image.shape[:2];up=xy[9]-xy[0];norm=np.linalg.norm(up)
        if norm<2:return previous
        up=up/norm;right=np.array([-up[1],up[0]],np.float32)
        center=np.mean(xy[[0,5,9,13,17]],axis=0)+up*previous[3]*.12
        relative=xy-center
        spread=max(np.max(np.abs(np.dot(relative,right))),np.max(np.abs(np.dot(relative,up))))
        desired=max(48.,2.8*spread)
        side=min(max(w,h)*1.4,max(previous[3]*.75,previous[3]*.6+desired*.4))
        return center,right,up,float(side)

    def _append(self,result,tracks,sample,rect,image):
        hand,world_hand,xy=sample;h,w=image.shape[:2]
        center=np.mean(xy[[0,5,9,13,17]],axis=0)
        if any(np.linalg.norm(center-np.array([np.mean([p.x for p in old])*w,
                                                np.mean([p.y for p in old])*h]))<.05*max(w,h)
               for old in result.hand_landmarks):return False
        result.hand_landmarks.append(hand);result.hand_world_landmarks.append(world_hand)
        tracks.append(self._next_rect(xy,rect,image));return True

    def _scan_palms(self,image,result,tracks):
        h,w=image.shape[:2];side=max(w,h);scale=192./side
        offset=np.array([(side-w)/2.,(side-h)/2.],np.float32)
        m=np.array([[scale,0,offset[0]*scale],[0,scale,offset[1]*scale]],np.float32)
        small=cv2.warpAffine(image,m,(192,192),flags=LINEAR)
        raw,scores=self.palm.run(tensor(small,192))
        palms=palm_detections(raw,scores,self.threshold)
        if not palms and palm_detections(raw,scores,.35):return False
        uncertain=False
        for box,pts,score in palms:
            if len(result.hand_landmarks)>=2:break
            box=(box*side)-np.tile(offset,2);pts=pts*side-offset
            rect=make_rect(box,pts)
            if rect is None:uncertain=True;continue
            sample=self._landmarks_at(image,rect)
            if sample is None:uncertain=True;continue
            self._append(result,tracks,sample,rect,image)
        return not uncertain

    def detect(self, image):
        self.frame_index+=1;result=Result();tracks=[]
        if self.tracks:
            for rect in self.tracks:
                sample=self._landmarks_at(image,rect)
                if sample is None or not self._append(result,tracks,sample,rect,image):
                    result=Result();tracks=[];break
            if tracks and (len(tracks)==2 or self.frame_index%4):
                self.tracks=tracks;return result,True
        # Run full-frame palm detection when tracking is lost, and every fourth
        # one-hand frame so a newly presented second hand is discovered quickly.
        valid=self._scan_palms(image,result,tracks)
        self.tracks=tracks if valid else []
        return result,valid


def annotate(frame,result):
    h,w=frame.shape[:2]; aa=getattr(cv2,'LINE_AA',getattr(getattr(cv2,'cv',None),'CV_AA',16))
    for hand in result.hand_landmarks:
        pts=[(int(p.x*w),int(p.y*h)) for p in hand]
        for a,b in CONNECTIONS:cv2.line(frame,pts[a],pts[b],(60,230,90),2,aa)
        for i,pt in enumerate(pts):cv2.circle(frame,pt,4 if i in (4,8,12,16,20) else 2,(40,130,255),-1,aa)
