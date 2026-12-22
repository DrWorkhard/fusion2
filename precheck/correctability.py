"""How much of a random coil error can be removed after assembly, and with which knobs?
Knobs: coil currents (16), rigid re-alignment of each coil (96), K small correction loops outside the coils' inner bore.
Weighted linear least squares on B.n of the outermost plasma surface; evaluated there and on inner surfaces."""
import sys
from common import *
from simsopt.geo import SurfaceRZFourier
WOUT=VMEC.replace("input.LandremanPaul2021_QA","wout_LandremanPaul2021_QA_lowres.nc")
fn=sys.argv[1] if len(sys.argv)>1 else "coils.json"
X,T,I=load(fn)
def geom(s):
    N=s.normal().reshape(-1,3); a=np.linalg.norm(N,axis=1)
    return s.gamma().reshape(-1,3), N/a[:,None], np.sqrt(a/a.sum())
S={"edge":geom(surface())}
for v in (0.5,0.25):
    S["s=%.2f"%v]=geom(SurfaceRZFourier.from_wout(WOUT,s=v,range="full torus",nphi=64,ntheta=32))
def bn(k,X,T,I): P,N,w=S[k]; return w*(field(P,X,T,I)*N).sum(1)
def lin(k,Xs,Ts): P,N,w=S[k]; return w[:,None]*np.einsum('nkj,nj->nk',np.asarray(_unit_(P,Xs,Ts)),N)
from common import _unit
_unit_=lambda P,Xs,Ts:_unit(jnp.asarray(P),jnp.asarray(Xs),jnp.asarray(Ts))
base={k:bn(k,X,T,I) for k in S}
print(fn,"nominal rms Bn:",{k:"%.1e"%np.linalg.norm(b) for k,b in base.items()})
# --- error ensemble (full nonlinear field)
E=Errors(X); M=100; sig=1e-3; D={k:[] for k in S}
for _ in range(M):
    g,dg=E.sample(sig)
    for k in S: D[k].append(bn(k,X+g,T+dg,I)-base[k])
D={k:np.array(v).T for k,v in D.items()}; e0={k:np.linalg.norm(v,axis=0) for k,v in D.items()}
print("sigma=1e-3 R error rms:",{k:"%.1e"%np.median(v) for k,v in e0.items()})
# --- knobs
def knob_cur(k): return lin(k,X,T)*I
def knob_rigid(k,h=1e-4):
    cols=[]
    for c in range(len(X)):
        x,t=X[c],T[c]; m=x.mean(0)
        for j in range(3):
            d=np.zeros(3); d[j]=h; cols.append((x+d,t,c))
        for j in range(3):
            w=np.zeros(3); w[j]=h; cols.append((x+np.cross(w,x-m),t+np.cross(w,t),c))
    A=lin(k,np.array([a for a,_,_ in cols]),np.array([b for _,b,_ in cols])); A0=lin(k,X,T)
    ci=[c for *_,c in cols]; return (A-A0[:,ci])*I[ci]/h
def knob_loops(k,off,n1,n2,a):
    P,N,w=S[k]; C,n=corrector_grid(off,n1,n2); return w[:,None]*np.einsum('nkj,nj->nk',loops(P,C,n,a),N)
K={"currents":{k:knob_cur(k) for k in S},"rigid":{k:knob_rigid(k) for k in S}}
L=dict(shim96=(.35,12,8),shim192=(.35,24,8),shim288=(.35,24,12))
for nme,(o,a,b) in L.items(): K[nme]={k:knob_loops(k,o,a,b,0.06) for k in S}
scale={"currents":1e-3,"rigid":1e-3}; Icoil=np.abs(I).mean()
print("%-28s"%"knobs"," ".join("%8s"%k for k in S),"  loop AT/coil AT  rigid move/sigma")
for combo in (["currents"],["rigid"],["currents","rigid"],["shim96"],["shim192"],["shim288"],["currents","shim96"],["currents","rigid","shim96"],["currents","rigid","shim192"]):
    sc=np.concatenate([np.full(K[c]["edge"].shape[1],scale.get(c,1e-3*Icoil)) for c in combo])
    A={k:np.hstack([K[c][k] for c in combo])*sc for k in S}
    U,s_,Vt=np.linalg.svd(A["edge"],full_matrices=False); lam=1e-3*s_[0]
    x=-(Vt.T*(s_/(s_**2+lam**2)))@(U.T@D["edge"]); y=x*sc[:,None]
    r=[np.median(np.linalg.norm(D[k]+A[k]@x,axis=0)/e0[k]) for k in S]
    sh=y[-K[combo[-1]]["edge"].shape[1]:] if "shim" in combo[-1] else np.zeros((1,M))
    print("%-28s"%"+".join(combo)," ".join("%8.3f"%v for v in r),"   %.4f"%(np.median(np.abs(sh).max(0))/Icoil))
