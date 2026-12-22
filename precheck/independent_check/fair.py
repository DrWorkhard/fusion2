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
rep("survey",np.zeros(112)); rep("aimed(stored)",y)
rep("Bn->0 capped",fit(W,0*Bnom,cap)); rep("Bn->design capped",fit(W,Bnom,cap))
big=np.concatenate([np.full(16,.05),np.full(96,.4)]); rep("Bn->design 5%/40%",fit(W,Bnom,big))
# low-pass of B.n in VMEC angles
ph=2*np.pi*np.arange(64)/64; th=2*np.pi*np.arange(32)/32; PH,TH=[v.ravel() for v in np.meshgrid(ph,th,indexing="ij")]
for N in (3,5,8,10):
    F=[]
    for m in range(0,7):
        for n in range(-N,N+1):
            if m>0 or n>=0: F+= [np.cos(m*TH-n*PH),np.sin(m*TH-n*PH)]
    F=np.array(F)*np.sqrt(2)/len(PH)
    rep("Bn lowpass |n|<=%d des"%N,fit(F,Bnom,cap))
# weighting by physical inverse: (Bn mode)/(m iota - n)
for N in (6,10):
  F=[]
  for m in range(0,7):
    for n in range(-N,N+1):
        if (m>0 or n>=0) and (m or n): F+= [q/(abs(m*.42-n)+.05) for q in (np.cos(m*TH-n*PH),np.sin(m*TH-n*PH))]
  F=np.array(F)*np.sqrt(2)/len(PH); rep("Bn/(m iota-n) |n|<=%d"%N,fit(F,Bnom,cap))
