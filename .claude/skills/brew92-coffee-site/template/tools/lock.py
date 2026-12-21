import cv2,numpy as np,sys,subprocess
from scipy.ndimage import gaussian_filter1d
src,ss,dur,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
cap=cv2.VideoCapture(src); fps=cap.get(5); cap.set(cv2.CAP_PROP_POS_MSEC,ss*1000)
step=max(1,round(fps/30)); frames=[]; n=int(dur*fps); i=0
while i<n:
    ok,f=cap.read()
    if not ok: break
    if i%step==0: frames.append(f)
    i+=1
H,W=frames[0].shape[:2]; sc=640/W
def g(f): return cv2.GaussianBlur(cv2.cvtColor(cv2.resize(f,None,fx=sc,fy=sc),cv2.COLOR_BGR2GRAY),(5,5),0).astype(np.float32)
ref=g(frames[len(frames)//2]); warp=np.eye(2,3,dtype=np.float32); P=[]
crit=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,100,1e-5)
for f in frames:
    try: _,warp=cv2.findTransformECC(ref,g(f),warp,cv2.MOTION_EUCLIDEAN,crit,None,5)
    except cv2.error: pass
    ang=np.arctan2(warp[1,0],warp[0,0]); P.append([warp[0,2]/sc,warp[1,2]/sc,ang])
P=np.array(P); Ps=gaussian_filter1d(P,sigma=2,axis=0,mode='nearest')
print(out,'raw range px',np.ptp(P[:,0]).round(2),np.ptp(P[:,1]).round(2),'deg',np.degrees(np.ptp(P[:,2])).round(3))
z=1.035; cx,cy=W/2,H/2
ow,oh=1920,1080
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{ow}x{oh}','-r','30','-i','-','-an','-c:v','libx264','-crf','20','-preset','slow','-pix_fmt','yuv420p','-g','30','-movflags','+faststart',out],stdin=subprocess.PIPE)
for f,(dx,dy,a) in zip(frames,Ps):
    # кадр f = ref, сдвинутый на (dx,dy,a); возвращаем обратно + лёгкий зум против краёв
    M=np.array([[np.cos(a),-np.sin(a),dx],[np.sin(a),np.cos(a),dy]],np.float32)
    Minv=cv2.invertAffineTransform(M)
    A=np.vstack([Minv,[0,0,1]]); Z=np.array([[z,0,cx*(1-z)],[0,z,cy*(1-z)],[0,0,1]])
    T=(Z@A)[:2]
    o=cv2.warpAffine(f,T,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)
    if (W,H)!=(ow,oh): o=cv2.resize(o,(ow,oh),interpolation=cv2.INTER_AREA)
    p.stdin.write(o.tobytes())
p.stdin.close(); p.wait()
