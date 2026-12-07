# -*- coding: utf-8 -*-
from __future__ import print_function
import os, sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'camera'))
from node_dashboard import render_dashboard, lamp_view
from fullframe_capture import HandCountGuard
import cv2
assert lamp_view({})==('UNKNOWN','NO DATA')
assert lamp_view({'on':0,'brightness':50,'source':'BOOT'})==('OFF','BOOT')
assert lamp_view({'on':1,'brightness':0,'delivery':'ACK'})==('ON / DARK','ACK')
g=HandCountGuard();assert g.accept(2);assert not g.accept(1);assert g.accept(2);assert not g.accept(1);assert not g.accept(1);assert g.accept(1)
status={'state':'ready','lamps':{'3':{'on':1,'brightness':80,'mode':1,'source':'ACK','delivery':'ACK','hops':2,'latency_ms':80},'4':{'on':0,'brightness':50,'mode':0,'source':'ACK','delivery':'NO ACK'}},'result':{'number':6,'confirmed':1,'expected':5},'metrics':{'commands':5,'acks':1,'failures':4}}
assert render_dashboard({},None,0,False).shape==(396,960,3)
assert render_dashboard(status,[3,3],600,True).shape==(396,960,3)
if len(sys.argv)>1:cv2.imwrite(sys.argv[1],render_dashboard(status,[3,3],600,True))
print('NODE_DASHBOARD_PASS: confirmed vs unknown, rendering, temporary hand loss')
