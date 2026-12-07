# -*- coding: utf-8 -*-
"""Classic silhouette counter; Python 2.7/3, OpenCV 2.4-compatible APIs.
Each ROI must contain one upright hand, wrist down, static background.
Counts protruding lobes, not anatomical landmarks. No inferred finger identities.
"""
from __future__ import division
import cv2
import numpy as np


def constant(name, old, default):
    return getattr(cv2, name, getattr(getattr(cv2, 'cv', None), old, default))


def frame_ok(frame):
    if frame is None or len(frame.shape) != 3 or frame.shape[2] != 3:
        return False
    # Detect the flat, saturated green corruption observed in this VM.
    b, g, r = [x.astype(np.int16) for x in cv2.split(frame)]
    green = (g > 70) & (g > 1.8 * (r + 1)) & (g > 1.8 * (b + 1)) & (abs(r-b) < 18)
    if np.mean(green) > .14:
        return False
    return np.std(frame[::8, ::8]) > 4


def foreground(frame, background, threshold):
    diff = cv2.absdiff(frame, background)
    mask = (np.max(diff, axis=2) >= threshold).astype(np.uint8) * 255
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    return cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)


def contours(mask):
    found = cv2.findContours(mask.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    return found[-2]


def count_mask(mask):
    """Return (valid, count, palm, tips, outline); empty ROI is valid 0.
    Refuse clutter, clipping on top/sides, and implausible palm sizes.
    """
    h,w = mask.shape
    cs = sorted(contours(mask), key=cv2.contourArea, reverse=True)
    cs = [c for c in cs if cv2.contourArea(c) > .008*w*h]
    if not cs:
        return (True, 0, None, [], None)
    c = cs[0]; area = cv2.contourArea(c)
    if len(cs)>1 and cv2.contourArea(cs[1])>.16*area:
        return (False, 0, None, [], c)
    x,y,cw,ch = cv2.boundingRect(c)
    if x<3 or x+cw>w-3 or y<3 or area>.67*w*h:
        return (False, 0, None, [], c)
    filled = np.zeros_like(mask)
    cv2.drawContours(filled,[c],-1,255,-1)
    # The palm lies in the upper 80% of ROI; exclude lower wrist/forearm.
    dist = cv2.distanceTransform(filled,constant('DIST_L2','CV_DIST_L2',2),5)
    dist[int(.80*h):,:] = 0
    _, radius, _, center = cv2.minMaxLoc(dist)
    cx,cy = center
    if not .065*min(h,w) <= radius <= .29*min(h,w) or cy>.76*h:
        return (False, 0, None, [], c)
    yy,xx = np.ogrid[:h,:w]
    dx=xx-cx; dy=yy-cy
    radial=np.sqrt(dx*dx+dy*dy)
    # Separate extended lobes outside the palm disk and reject downward wrist.
    lobes = ((filled>0)&(radial>1.29*radius)&(dy<.64*radius)).astype(np.uint8)*255
    tips=[]
    for lobe in contours(lobes):
        if cv2.contourArea(lobe)<.10*radius*radius:
            continue
        pts=lobe.reshape(-1,2)
        lengths=(pts[:,0]-cx)**2+(pts[:,1]-cy)**2
        far=pts[int(np.argmax(lengths))]
        if float(np.max(lengths))<(1.63*radius)**2:
            continue
        tips.append((int(far[0]),int(far[1])))
    if len(tips)>5:
        return (False,0,(cx,cy,int(radius)),tips,c)
    return (True,len(tips),(cx,cy,int(radius)),tips,c)


def boxes(width,height):
    # Independent, non-overlapping regions; leave middle free for user's face.
    return [(int(.035*width),int(.10*height),int(.465*width),int(.92*height)),
            (int(.535*width),int(.10*height),int(.965*width),int(.92*height))]
