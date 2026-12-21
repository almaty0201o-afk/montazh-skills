import cv2,numpy as np,sys
# сдвиг каждого кадра относительно ПЕРВОГО (абсолютный дрейф) и между соседними
p=sys.argv[1]; cap=cv2.VideoCapture(p); ref=None; prev=None; a=[]; d=[]
while True:
    ok,f=cap.read()
    if not ok: break
    g=cv2.cvtColor(cv2.resize(f,(960,540)),cv2.COLOR_BGR2GRAY).astype(np.float32)
    if ref is None: ref=g
    (dx,dy),_=cv2.phaseCorrelate(ref,g); a.append(np.hypot(dx,dy))
    if prev is not None:
        (ex,ey),_=cv2.phaseCorrelate(prev,g); d.append(np.hypot(ex,ey))
    prev=g
print(p.split('\\')[-1][-22:],'frames',len(a),'drift max px(960w)',round(max(a),2),'frame-to-frame mean',round(np.mean(d),3),'p95',round(np.percentile(d,95),3))
