import cv2,numpy as np,sys,os
# где движение (люди): средняя разница кадров по столбцам → лучшее окно шириной 9:16
p,outimg=sys.argv[1],sys.argv[2]
cap=cv2.VideoCapture(p); prev=None; acc=None; first=None; n=0
while True:
    ok,f=cap.read()
    if not ok: break
    g=cv2.GaussianBlur(cv2.cvtColor(cv2.resize(f,(480,270)),cv2.COLOR_BGR2GRAY),(5,5),0).astype(np.float32)
    if first is None: first=cv2.resize(f,(480,270))
    if prev is not None:
        d=np.abs(g-prev); d[d<6]=0; acc=d if acc is None else acc+d
    prev=g; n+=1
col=acc.sum(0); col=np.convolve(col,np.ones(15)/15,'same')
W=480; win=int(270*9/16)  # 152
best=max(range(0,W-win+1),key=lambda x:col[x:x+win].sum())
cen=(best+win/2)/W
vis=first.copy(); heat=cv2.applyColorMap(cv2.normalize(acc,None,0,255,cv2.NORM_MINMAX).astype(np.uint8),cv2.COLORMAP_JET)
vis=cv2.addWeighted(vis,.65,heat,.35,0); cv2.rectangle(vis,(best,0),(best+win,269),(255,255,255),2)
cv2.imwrite(outimg,vis); print(os.path.basename(p),'center',round(cen,3))
