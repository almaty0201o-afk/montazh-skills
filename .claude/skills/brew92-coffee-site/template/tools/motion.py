import cv2,numpy as np,sys
p=sys.argv[1]; cap=cv2.VideoCapture(p); fps=cap.get(5); prev=None; out=[]; i=0
while True:
    ok,f=cap.read()
    if not ok: break
    if i%2==0:
        g=cv2.cvtColor(cv2.resize(f,(480,270)),cv2.COLOR_BGR2GRAY).astype(np.float32)
        if prev is not None:
            (dx,dy),_=cv2.phaseCorrelate(prev,g); out.append((i/fps,abs(dx)+abs(dy)))
        prev=g
    i+=1
t=np.array(out)
# скользящее окно 3 с: средний сдвиг
for W in (3.0,):
    best=[]
    for s in np.arange(0,t[-1,0]-W,0.25):
        m=t[(t[:,0]>=s)&(t[:,0]<s+W),1].mean(); best.append((m,s))
    best.sort(); print(p.split('\\')[-1],'dur',round(t[-1,0],1),'overall',round(t[:,1].mean(),3),'best3s',[(round(s,2),round(m,3)) for m,s in best[:3]])
    # профиль по секундам
    print(' per-sec:',[round(t[(t[:,0]>=k)&(t[:,0]<k+1),1].mean(),2) for k in range(int(t[-1,0]))])
