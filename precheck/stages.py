"""Main precheck: how much does field-based correction add beyond ordinary surveying of the coils?
usage: stages.py coilset sigma/R correlation_length first count
A as built | B every coil put back to its best geometric position (no field data) | C = B + currents + loops from field data
D = field-based alignment + currents + loops. Symmetry error = all non-axisymmetric Boozer modes |n|<=20 (contains the
ripple of the 16 coils, which perfect coils have too); 'long' = modes |n|<=10 only."""
import sys, closed_loop as cl
from closed_loop import *
from quasisym import follow
def qs(chi,b,turns):
    ph=np.abs(chi)*2*np.pi*turns/abs(chi[-1])*(1-1/len(chi)); win=np.hanning(len(b))
    ios=np.linspace(0.36,0.48,1201); io=ios[np.abs(np.exp(-1j*np.outer(ios,ph))@((b-b.mean())*win)).argmax()]
    c=[(m,k) for m in range(5) for k in range(-20,21) if m>0 or k>=0]; p=np.array([[m*io-k] for m,k in c])*ph
    A=np.concatenate([np.cos(p),np.sin(p)]).T*win[:,None]; x=np.linalg.solve(A.T@A+1e-9*np.eye(A.shape[1])*len(b),A.T@(b*win))
    a=(x[:len(c)]**2+x[len(c):]**2)/2; k=np.array([q[1] for q in c])
    return np.sqrt(a[k!=0].sum())/b.mean(), np.sqrt(a[(k!=0)&(abs(k)<=10)].sum())/b.mean()
def survey(Xe,Te):
    """Kabsch fit of every built coil onto its design shape."""
    X2,T2=Xe.copy(),Te.copy()
    for c in range(len(X)):
        a,b=Xe[c]-Xe[c].mean(0),X[c]-X[c].mean(0); U,_,Vt=np.linalg.svd(a.T@b); d=np.diag([1,1,np.sign(np.linalg.det(U@Vt))])
        R=(U@d@Vt).T; X2[c]=a@R.T+X[c].mean(0); T2[c]=Te[c]@R.T
    return X2,T2
if __name__=="__main__":
    sig,ell,first,count=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
    edge=surface(8,64).gamma()[0][:,0].max(); R0=np.array([1.17,1.22,edge-0.03]); turns=60; L6,LT6=loop_xt(nq=60); e=slice(None,None,2)
    def rep(tag,x,t,i,l=None):
        if l is None: l=np.zeros(len(LX))
        chi,b,_,_=follow(np.concatenate([x[:,e],L6]),np.concatenate([t[:,e],LT6]),np.concatenate([i,l*ref]),R0,turns)
        q=np.max([qs(chi[:,j],b[:,j],turns) for j in range(3)],axis=0)
        print("%g %g %d %-10s all %.3e long %.3e  loop %.3f  rmsBn %.2e"%(sig,ell,smp,tag,*q,np.abs(l).max(),np.linalg.norm(w*(bn(x,t,i)+unit(LX,LT)@l*ref))),flush=True)
    smp=-1
    if first==0: rep("perfect",X,T,I)
    for smp in range(first,first+count):
        g_,dg=Errors(X,length=ell,seed=100+smp).sample(sig); Xe,Te=X+g_,T+dg; rep("A",Xe,Te,I)
        Xs,Ts=survey(Xe,Te); rep("B",Xs,Ts,I)
        rep("C",*run(Xs,Ts,3e-4,nit=2,rigid=False)[:4]); rep("D",*run(Xe,Te,3e-4,nit=2)[:4])
