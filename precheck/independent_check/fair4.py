import sys; seed=int(sys.argv[1]); sys.argv=["x","none"]
from target import *
from common import _unit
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
big=np.concatenate([np.full(16,.05),np.full(96,.4)])
def aim(cap2,nit=2):
    yy=np.zeros(112); 
    for _ in range(nit):
        a=amps(x,t,I*(1+yy[:16]),yy[16:])[:,LONG].ravel()
        yy=lsq_linear(np.vstack([J*cap2,1e-5*np.eye(112)]),np.concatenate([-a+J@yy,np.zeros(112)]),bounds=(-1,1)).x*cap2
    return yy

a0=amps(x,t,I,np.zeros(96))[:,LONG].ravel(); lin=lambda y:np.sqrt((((a0+J@y).reshape(3,-1))**2).sum(1)/2).max()
def mk(N,M,p):
    F=[];lab=[]
    for m in range(0,M+1):
        for n in range(-N,N+1):
            if (m>0 or n>=0) and (m or n):
                q=1/(abs(m*.42-n)+.03)**p; F+=[np.cos(m*TH-n*PH)*q,np.sin(m*TH-n*PH)*q]; lab.append((m,n))
    return np.array(F)*np.sqrt(2)/len(PH),lab
ph=2*np.pi*np.arange(64)/64; th=2*np.pi*np.arange(32)/32; PH,TH=[v.ravel() for v in np.meshgrid(ph,th,indexing="ij")]
FF,lab=mk(4,4,1)
def show(tag,yy):
    r=FF@(b0+A@yy-Bnom); e=np.sqrt((r.reshape(-1,2)**2).sum(1)/2); o=np.argsort(-e)[:5]
    print("   disp-norm %.2e linQS %.2e top"%(np.linalg.norm(r),lin(yy)),[(lab[i],"%.1e"%e[i]) for i in o]); rep(tag,yy)

LM=[mn for mn,q in zip(MN,LONG) if q]
def top(yy):
    a=amps(x,t,I*(1+yy[:16]),yy[16:])[:,LONG][2]; e=np.sqrt((a**2).sum(1)/2); return [(LM[i],"%.1e"%e[i]) for i in np.argsort(-e)[:6]]
UX=np.asarray(_unit(jnp.asarray(P),jnp.asarray(x),jnp.asarray(t))); UL=np.asarray(_unit(jnp.asarray(P),jnp.asarray(LX),jnp.asarray(LT)))
Bd=field(P,X,T,I); B0=field(P,x,t,I); AV=np.concatenate([UX*I[None,:,None],UL*ref],1).transpose(0,2,1) # n,3,112
bh=Bd/np.linalg.norm(Bd,axis=1)[:,None]
def vfit(kind,lim,N=None):
    if kind=="vec": AA=(w[:,None,None]*AV).reshape(-1,112); rr=(w[:,None]*(B0-Bd)).ravel()
    if kind=="mod":
        AA=w[:,None]*np.einsum('nkj,nk->nj',AV,bh); rr=w*((B0-Bd)*bh).sum(1)
    return lsq_linear(np.vstack([AA*lim,1e-6*np.eye(112)]),np.concatenate([-rr,np.zeros(112)]),bounds=(-1,1)).x*lim
def rv(tag,yy): 
    dB=B0+AV@yy-Bd; print("  rms dB vec %.2e  dB_par %.2e"%(np.linalg.norm(w[:,None]*dB),np.linalg.norm(w*(dB*bh).sum(1))),top(yy)); rep(tag,yy)
rv("survey",np.zeros(112)); rv("aimed",y)
for k in ("vec","mod"):
    for n_,l_ in (("cap",cap),("wide",big)): rv(k+" "+n_,vfit(k,l_))
