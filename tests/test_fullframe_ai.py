#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Portable AI model smoke test, Python 2.7/3; optional photo is offline only."""
from __future__ import print_function, division
import argparse, os, sys, time
import cv2
import numpy as np
base=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.path.join(base,'camera'))
from fullframe_vision import FullFrameDetector, anchors
from fullframe_capture import infer
from portable_tflite import backend, matmul
from vision import FingerTracker, finger_total

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--image',help='Optional photo; no commands')
p.add_argument('--expect',type=int,help='Optional expected total for the photo')
args=p.parse_args()
assert anchors().shape==(2016,2)
a=np.array([[1,2,3],[4,5,6]],np.float32);b=np.array([[1,0],[0,1],[2,3]],np.float32)
assert np.allclose(matmul(a,b),[[7,11],[16,23]])
d=FullFrameDetector(os.path.join(base,'camera','models','hand_landmarker.task'))
blank=np.zeros((480,640,3),np.uint8)+120
start=time.time();res,valid=d.detect(blank)
assert valid and len(res.hand_landmarks)==0
print('AI_MODEL_PASS: original model checksum, real palm inference on blank image, BLAS sanity; %s; %.1f ms'%(backend(),(time.time()-start)*1000))
# Directly execute the landmark graph even without a detected palm.
start=time.time();outputs=d.landmark.run(np.zeros((1,224,224,3),np.float32))
assert [x.shape for x in outputs]==[(1,63),(1,1),(1,1),(1,63)]
assert all(np.isfinite(x).all() for x in outputs)
print('AI_LANDMARK_PASS: 21 image + 21 world points; %.1f ms'%((time.time()-start)*1000))
corrupt=blank.copy();corrupt[120:,:,0]=0;corrupt[120:,:,1]=180;corrupt[120:,:,2]=0
assert infer(d,FingerTracker(),corrupt)[1] is None
print('AI_CORRUPT_FRAME_PASS: no measured input for corrupted image')
if args.image:
    image=cv2.imread(args.image);assert image is not None
    start=time.time();result,m,reason=infer(d,FingerTracker(),image)
    if m is None:raise AssertionError(reason)
    print('AI_PHOTO: %d hands, total=%d, %.1f ms'%(len(result.hand_landmarks),finger_total(m[1],m[2]),(time.time()-start)*1000))
    if args.expect is not None:assert finger_total(m[1],m[2])==args.expect
