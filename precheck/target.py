"""Second precheck: aim the correction at the quantity that matters.
Instead of minimising B.n everywhere, minimise directly the long-wave symmetry-breaking Boozer amplitudes (|n|<=10, 3 surfaces)
using only knobs available in operation: 16 coil currents + 96 loops. The response matrix comes from the perfect design.
usage: target.py jac part nparts | target.py run sigma ell first count [cap]"""
import sys, glob
from stages import *
edge=surface(8,64).gamma()[0][:,0].max(); R0=np.array([1.17,1.22,edge-0.03]); TURNS=60; NS=64; L6,LT6=loop_xt(nq=60); e2=slice(None,None,2)
MN=[(m,k) for m in range(5) for k in range(-20,21) if m>0 or k>=0]; K=np.array([k for _,k in MN]); LONG=(K!=0)&(abs(K)<=10)
@jax.jit
def _tr(X,T,I):
    h=2*np.pi/NS
    def f(y,ph):
        R,Z=y[:,0],y[:,1]; p=jnp.stack([R*jnp.cos(ph),R*jnp.sin(ph),Z],1); d=p[:,None,None]-X[None]; r3=(d**2).sum(-1)**1.5
        B=MU0/4/jnp.pi*jnp.einsum('c,ncqk->nk',I,jnp.cross(T[None],d)/r3[...,None])/X.shape[1]
        BR=B[:,0]*jnp.cos(ph)+B[:,1]*jnp.sin(ph); BP=-B[:,0]*jnp.sin(ph)+B[:,1]*jnp.cos(ph); b2=(B**2).sum(1)
        return jnp.stack([R*BR/BP,R*B[:,2]/BP,R*b2/BP],1), jnp.sqrt(b2)
    def st(y,k):
        ph=k*h; k1,b=f(y,ph);k2,_=f(y+h/2*k1,ph+h/2);k3,_=f(y+h/2*k2,ph+h/2);k4,_=f(y+h*k3,ph+h)
        return y+h/6*(k1+2*k2+2*k3+k4),(y[:,2],b)
    return jax.lax.scan(st,jnp.stack([jnp.asarray(R0),jnp.zeros(3),jnp.zeros(3)],1),jnp.arange(NS*TURNS))[1]
def amps(x,t,i,l):
    """(3, modes, 2) cos/sin amplitudes of |B|/<|B|>, phases measured from the start point phi=0, Z=0."""
    chi,b=map(np.asarray,_tr(jnp.asarray(np.concatenate([x[:,e2],L6])),jnp.asarray(np.concatenate([t[:,e2],LT6])),jnp.asarray(np.concatenate([i,l*ref])))); out=[]
    for j in range(3):
        ph=np.abs(chi[:,j])*2*np.pi*TURNS/abs(chi[-1,j])*(1-1/len(chi)); y=b[:,j]; win=np.hanning(len(y)); s=(y-y.mean())*win
        g=lambda io:-abs(np.exp(-1j*io*ph)@s); from scipy.optimize import minimize_scalar
        ios=np.linspace(.36,.48,241); io=ios[np.argmin([g(v) for v in ios])]; io=minimize_scalar(g,bounds=(io-5e-4,io+5e-4),method="bounded",options=dict(xatol=1e-7)).x
        p=np.array([m*io-k for m,k in MN])[:,None]*ph; A=np.concatenate([np.cos(p),np.sin(p)]).T*win[:,None]
        c=np.linalg.solve(A.T@A+1e-9*len(y)*np.eye(A.shape[1]),A.T@(y*win)); out.append(np.stack([c[:len(MN)],c[len(MN):]],1)/y.mean())
    return np.array(out)
def score(a): r=lambda s:np.sqrt((a[:,s]**2).sum((1,2))/2).max(); return r(K!=0),r(LONG)
z=np.zeros(len(LX))
if sys.argv[1]=="jac":
    p,n=int(sys.argv[2]),int(sys.argv[3]); cols={}
    for q in range(p,112,n):
        d=np.zeros(112); d[q]=1; h=1e-3 if q<16 else 3e-3
        A=[amps(X,T,I*(1+s*h*d[:16]),s*h*d[16:]) for s in (1,-1)]; cols[str(q)]=(A[0]-A[1])[:,LONG].ravel()/2/h
    np.savez("results/jac_%d.npz"%p,**cols)
elif sys.argv[1]=="run":
    sig,ell,first,count=float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); cap=float(sys.argv[6]) if len(sys.argv)>6 else .02
    J=np.zeros((3*LONG.sum()*2,112))
    for f in glob.glob("results/jac_*.npz"):
        for k,v in np.load(f).items(): J[:,int(k)]=v
    from scipy.optimize import lsq_linear
    rng=np.random.default_rng(first); lim=np.concatenate([np.full(16,.01),np.full(96,cap)])
    def fix(x,t):
        y=np.zeros(112)
        for _ in range(3):
            a=amps(x,t,I*(1+y[:16]),y[16:])[:,LONG].ravel(); a=a+2e-5*rng.standard_normal(a.shape)       # reconstruction noise per mode
            M=np.vstack([J*lim,1e-5*np.eye(112)]); r=np.concatenate([-a+J@y,np.zeros(112)])
            y=lsq_linear(M,r,bounds=(-1,1)).x*lim
        return y
    def rep(tag,x,t,y): print("%g %g %d %-8s all %.3e long %.3e loop %.3f"%((sig,ell,smp,tag)+score(amps(x,t,I*(1+y[:16]),y[16:]))+(np.abs(y[16:]).max(),)),flush=True)
    smp=-1; o=np.zeros(112)
    if first==0: rep("perfect",X,T,o); rep("perf+cur",X,T,fix(X,T))
    for smp in range(first,first+count):
        g_,dg=Errors(X,length=ell,seed=100+smp).sample(sig); Xe,Te=X+g_,T+dg; Xs,Ts=survey(Xe,Te)
        rep("A",Xe,Te,o); rep("B",Xs,Ts,o); rep("C-target",Xs,Ts,fix(Xs,Ts))
        x,t,i,l,_=run(Xe,Te,3e-4,nit=2,shims=False); y=np.concatenate([i/I-1,l]); rep("rigid",x,t,y)
        # D: field-based alignment, then targeted currents
        yy=fix(x,t); rep("D-target",x,t,yy)
