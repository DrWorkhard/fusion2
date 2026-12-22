import sys; seed=int(sys.argv[1]); sys.argv=["x","none"]
from target import *
from scipy.optimize import lsq_linear
import time
f=np.load("results/corr_0.003_0.25_%d.npz"%seed); x,t,y=f["x"],f["t"],f["y"]
LX2,LT2=LX,LT
print("loops-to-coil min dist", min(np.linalg.norm(L6[l][:,None]-X[c][None],axis=2).min() for l in range(96) for c in range(16)))
d=np.array([min(np.linalg.norm(L6[l][:,None]-X[c][None],axis=2).min() for c in range(16)) for l in range(96)]); print("loops <0.05R from coil filament:",(d<.05).sum(), "<0.03:",(d<.03).sum())
print("saturated: cur",(abs(y[:16])>.0099).sum(),"/16 loops",(abs(y[16:])>.0198).sum(),"/96  rms loop",np.sqrt((y[16:]**2).mean()))
Bnom=bn(X,T,I); b0=bn(x,t,I); A=np.hstack([unit(x,t)*I,unit(LX,LT)*ref])
def rep(tag,y):
    a=score(amps(x,t,I*(1+y[:16]),y[16:])); r=b0+A@y
    print("%-26s all %.2e long %.2e rmsBn %.2e rms(Bn-des) %.2e maxI %.3f loop %.3f"%(tag,*a,np.linalg.norm(w*r),np.linalg.norm(w*(r-Bnom)),abs(y[:16]).max(),abs(y[16:]).max()),flush=True)
def fit(W,target,lim,reg=1e-6):
    M=np.vstack([W@(A*lim),reg*np.eye(112)]); return lsq_linear(M,np.concatenate([-W@(b0-target),np.zeros(112)]),bounds=(-1,1)).x*lim
cap=np.concatenate([np.full(16,.01),np.full(96,.02)]); W=np.diag(w)

J=np.zeros((3*LONG.sum()*2,112))
for f_ in glob.glob("results/jac_*.npz"):
    for k,v in np.load(f_).items(): J[:,int(k)]=v
print("sv J*cap",np.round(np.linalg.svd(J*cap,compute_uv=False)[[0,1,2,3,5,8,12,16,24,32,48,64]]*1e4,2))
close=d<.05
def aim(cap2,nit=2):
    yy=np.zeros(112); 
    for _ in range(nit):
        a=amps(x,t,I*(1+yy[:16]),yy[16:])[:,LONG].ravel()
        yy=lsq_linear(np.vstack([J*cap2,1e-5*np.eye(112)]),np.concatenate([-a+J@yy,np.zeros(112)]),bounds=(-1,1)).x*cap2
    return yy
c1=cap.copy(); c1[16:]=1e-9; rep("aim currents only 1%",aim(c1))
c2=cap.copy(); c2[16:][close]=1e-9; rep("aim w/o 24 colliding",aim(c2))
# low-pass of B.n in VMEC angles
ph=2*np.pi*np.arange(64)/64; th=2*np.pi*np.arange(32)/32; PH,TH=[v.ravel() for v in np.meshgrid(ph,th,indexing="ij")]
for N in ():
    F=[]
    for m in range(0,7):
        for n in range(-N,N+1):
            if m>0 or n>=0: F+= [np.cos(m*TH-n*PH),np.sin(m*TH-n*PH)]
    F=np.array(F)*np.sqrt(2)/len(PH)
    rep("Bn lowpass |n|<=%d des"%N,fit(F,Bnom,cap))
# weighting by physical inverse: (Bn mode)/(m iota - n)
for N in (4,10):
  F=[]
  for m in range(0,7):
    for n in range(-N,N+1):
        if (m>0 or n>=0) and (m or n): F+= [q/(abs(m*.42-n)+.05) for q in (np.cos(m*TH-n*PH),np.sin(m*TH-n*PH))]
  F=np.array(F)*np.sqrt(2)/len(PH); rep("Bn/(m iota-n) |n|<=%d"%N,fit(F,Bnom,cap))
