"""Measure -> correct -> re-measure loop with noisy field data, full nonlinear Biot-Savart.
Stage A: rigid re-alignment of all coils + currents. Stage B: 96 loops + currents only (what stays adjustable in operation).
Noise: each of 1024 probe points returns B.n with independent error eta (in units of the mean field)."""
import sys, pickle
from common import *
from common import _unit
X,T,I=load(); ref=np.abs(I).mean()
s=surface(); g=s.normal().reshape(-1,3); a=np.linalg.norm(g,axis=1); P=s.gamma().reshape(-1,3); N=g/a[:,None]; w=np.sqrt(a/a.sum())
C,n=corrector_grid(.35,12,8)
def loop_xt(a=0.06,nq=24):
    ph=2*np.pi*np.arange(nq)/nq; Xs=[];Ts=[]
    for c,m in zip(C,n):
        u=np.cross(m,[0,0,1.]);u/=np.linalg.norm(u);v=np.cross(m,u)
        Xs.append(c+a*(np.cos(ph)[:,None]*u+np.sin(ph)[:,None]*v)); Ts.append(2*np.pi*a*(-np.sin(ph)[:,None]*u+np.cos(ph)[:,None]*v))
    return np.array(Xs),np.array(Ts)
LX,LT=loop_xt()
def bn(X,T,I): return (field(P,X,T,I)*N).sum(1)
def unit(X,T): return np.einsum('nkj,nj->nk',np.asarray(_unit(jnp.asarray(P),jnp.asarray(X),jnp.asarray(T))),N)
def move(X,T,q):
    from scipy.spatial.transform import Rotation as R
    X2=X.copy();T2=T.copy()
    for c in range(len(X)):
        m=X[c].mean(0); r=R.from_rotvec(q[c,3:]).as_matrix(); X2[c]=(X[c]-m)@r.T+m+q[c,:3]; T2[c]=T[c]@r.T
    return X2,T2
def rigid_jac(h=1e-4):
    cols=[]; b=unit(X,T)
    for j in range(6):
        q=np.zeros((len(X),6)); q[:,j]=h; x,t=move(X,T,q); cols.append((unit(x,t)-b)*I/h)
    return np.stack(cols,2).reshape(len(P),-1)          # columns ordered coil, dof
Jr=rigid_jac(); Ji=unit(X,T)*I; Jl=unit(LX,LT)*ref
def solve(J,sc,y,reg):
    A=w[:,None]*J*sc; U,S,V=np.linalg.svd(A,full_matrices=False); return -sc*(V.T@(S/(S**2+reg**2)*(U.T@(w*y))))
rng=np.random.default_rng(1)
def run(Xe,Te,eta,nit=3,shims=True,rigid=True):
    x,t,i,l=Xe,Te,I.copy(),np.zeros(len(LX))
    tot=lambda:bn(x,t,i)+(unit(LX,LT)@l)*ref
    meas=lambda:tot()+rng.standard_normal(len(P))*eta*np.sqrt(len(P)/1024)
    reg=max(1e-4,eta*np.sqrt(1/1024))*0.3
    for _ in range(nit*rigid):
        J=np.hstack([Jr,Ji]); sc=np.concatenate([np.full(96,3e-3),np.full(16,3e-3)])
        q=solve(J,sc,meas(),reg); x,t=move(x,t,q[:96].reshape(-1,6)); i=i*(1+q[96:])
    for _ in range(nit*shims):
        J=np.hstack([Jl,Ji]); sc=np.concatenate([np.full(96,3e-2),np.full(16,3e-3)])
        q=solve(J,sc,meas(),reg); l=l+q[:96]; i=i*(1+q[96:])
    return x,t,i,l,np.linalg.norm(w*tot())
if __name__=="__main__":
    nom=np.linalg.norm(w*bn(X,T,I)); print("design (perfect coils): %.2e"%nom)
    print("sigma/R   eta     uncorrected  currents+rigid  shims+currents  both    max|loop|/coil")
    for sig in [float(sys.argv[1])] if len(sys.argv)>1 else (1e-3,3e-3,1e-2):
        for eta in [float(sys.argv[2])] if len(sys.argv)>2 else (0,3e-4,1e-3,3e-3):
            E=Errors(X,seed=5); out=[]
            for _ in range(8):
                g_,dg=E.sample(sig); Xe,Te=X+g_,T+dg
                u=np.linalg.norm(w*bn(Xe,Te,I)); r=run(Xe,Te,eta,shims=False)[4]; h=run(Xe,Te,eta,rigid=False)[4]; f=run(Xe,Te,eta)
                out.append((u,r,h,f[4],np.abs(f[3]).max()))
            print("%.0e  %.0e   %.2e     %.2e        %.2e       %.2e  %.3f"%((sig,eta)+tuple(np.median(out,axis=0))))
