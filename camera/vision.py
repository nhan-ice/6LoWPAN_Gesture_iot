"""Camera geometry and free finger counting. Stable command gate runs in Contiki."""
from __future__ import division
from math import acos, degrees, sqrt
from collections import deque

CONNECTIONS = ((0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),
               (5,9),(9,10),(10,11),(11,12),(9,13),(13,14),(14,15),
               (15,16),(13,17),(0,17),(17,18),(18,19),(19,20))

def distance(a, b):
    return sqrt(sum((x-y)**2 for x,y in zip(a,b)))

def angle(a, b, c):
    u=tuple(x-y for x,y in zip(a,b));v=tuple(x-y for x,y in zip(c,b))
    norm=distance(a,b)*distance(c,b)
    if norm<1e-10:return 0.0
    return degrees(acos(max(-1.0,min(1.0,sum(x*y for x,y in zip(u,v))/norm))))

def finger_total(right, left):
    if not (isinstance(right, int) and isinstance(left, int) and 0<=right<=31 and 0<=left<=31):
        raise ValueError("Each hand mask must be 0..31")
    return bin(right).count("1")+bin(left).count("1")

def pose_number(right, left):
    total=finger_total(right,left)
    return total if 1<=total<=6 else 0

class FingerTracker:
    """Joint angles + hysteresis; uses world landmarks to tolerate hand rotation."""
    def __init__(self):
        self.states={"Right":[False]*5,"Left":[False]*5}
        # Slot names retained for the wire format; these are tracks, not anatomy.
        self.positions={}
        self.history={side:deque(maxlen=3) for side in ('Right','Left')}

    def reset(self):
        self.__init__()

    def mask(self, points, side, image_points=None, image_aspect=4/3):
        if len(points)!=21:raise ValueError("Expected 21 hand landmarks")
        p=[(float(a.x),float(a.y),float(a.z)) if hasattr(a,'x') else tuple(a) for a in points]
        if any(not all(-10<v<10 for v in point) for point in p):raise ValueError("Invalid hand coordinates")
        palm=max(distance(p[5],p[17]),1e-6)
        image=None
        if image_points is not None:
            if len(image_points)!=21:raise ValueError('Expected 21 image landmarks')
            image=[(float(a.x)*image_aspect,float(a.y)) if hasattr(a,'x') else (float(a[0])*image_aspect,float(a[1])) for a in image_points]
            if any(not all(-10<v<10 for v in point) for point in image):raise ValueError('Invalid projected hand')
            if distance(image[5],image[17])<1e-4:image=None
        previous=self.states[side];state=[]
        thumb_straight=min(angle(p[1],p[2],p[3]),angle(p[2],p[3],p[4]))
        thumb_reach=distance(p[4],p[17])/palm
        state.append(thumb_straight>(135 if previous[0] else 145) and thumb_reach>(1.0 if previous[0] else 1.15))
        for j,(mcp,pip,dip,tip) in enumerate(((5,6,7,8),(9,10,11,12),(13,14,15,16),(17,18,19,20)),1):
            straight=min(angle(p[mcp],p[pip],p[dip]),angle(p[pip],p[dip],p[tip]))
            reach=distance(p[tip],p[0])/max(distance(p[pip],p[0]),1e-6)
            opened=straight>(140 if previous[j] else 150) and reach>(1.0 if previous[j] else 1.12)
            if image is not None:
                projected=min(angle(image[mcp],image[pip],image[dip]),angle(image[pip],image[dip],image[tip]))
                projected_reach=distance(image[tip],image[0])/max(distance(image[pip],image[0]),1e-6)
                outward=angle(image[0],image[mcp],image[pip])
                # Foreshortened/noisy world landmarks must not hide a clearly extended finger.
                strong_projection=projected>(145 if previous[j] else 155) and projected_reach>(1.08 if previous[j] else 1.20) and outward>110
                folded_projection=(projected<105 and projected_reach<1.0) or outward<95
                opened=(opened or strong_projection) and not folded_projection
            state.append(opened)
        self.states[side]=state
        return sum((1<<i) for i,opened in enumerate(state) if opened)

    def read(self, result, image_aspect=4/3):
        if not result.hand_landmarks:
            self.reset();return False,0,0
        hands=[]
        for i,landmarks in enumerate(result.hand_landmarks):
            if len(landmarks)!=21 or len(result.hand_world_landmarks[i])!=21:continue
            center=tuple(sum(getattr(landmarks[j],axis) for j in (0,5,9,13,17))/5 for axis in ('x','y'))
            if not all(0<=v<=1 for v in center):continue
            # Never count two nearly identical detections of the same palm.
            if any(distance(center,h[0])<.08 for h in hands):continue
            hands.append((center,result.hand_world_landmarks[i],landmarks))
        hands=hands[:2]
        if not hands:self.reset();return False,0,0
        slots=('Right','Left')
        if len(hands)==2:
            if len(self.positions)==2:
                direct=sum(distance(hands[i][0],self.positions[side]) for i,side in enumerate(slots))
                crossed=sum(distance(hands[1-i][0],self.positions[side]) for i,side in enumerate(slots))
                if crossed<direct:hands.reverse()
            elif len(self.positions)==1:
                side=next(iter(self.positions))
                nearest=min(range(2),key=lambda i:distance(hands[i][0],self.positions[side]))
                if nearest!=(0 if side=='Right' else 1):hands.reverse()
            else:hands.sort(key=lambda h:h[0][0])
            assignment=dict(zip(slots,hands))
        else:
            side=min(self.positions,key=lambda s:distance(hands[0][0],self.positions[s])) if self.positions else 'Right'
            assignment={side:hands[0]}
        found={}
        for side,(center,points,image_points) in assignment.items():
            if side in self.positions and distance(center,self.positions[side])>.35:
                self.states[side]=[False]*5;self.history[side].clear()
            try:
                raw=self.mask(points,side,image_points,image_aspect)
                history=self.history[side];history.append(raw)
                found[side]=sum((1<<j) for j in range(5) if sum(bool(mask&(1<<j)) for mask in history)>len(history)/2)
            except ValueError:self.reset();return False,0,0
        self.positions={side:hand[0] for side,hand in assignment.items()}
        for side in slots:
            if side not in found:self.states[side]=[False]*5;self.history[side].clear()
        return True,found.get('Right',0),found.get('Left',0)

def open_detector(model_path):
    import mediapipe as mp
    opts=mp.tasks.vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(model_path)),
        running_mode=mp.tasks.vision.RunningMode.VIDEO,
        num_hands=2,min_hand_detection_confidence=0.6,
        min_hand_presence_confidence=0.6,min_tracking_confidence=0.6)
    return mp.tasks.vision.HandLandmarker.create_from_options(opts)

def draw_hands(frame, result):
    import cv2
    h,w=frame.shape[:2]
    for hand in result.hand_landmarks:
        pts=[(int(p.x*w),int(p.y*h)) for p in hand]
        for a,b in CONNECTIONS:cv2.line(frame,pts[a],pts[b],(30,210,90),2,cv2.LINE_AA)
        for xy in pts:cv2.circle(frame,xy,4,(10,80,255),-1,cv2.LINE_AA)
