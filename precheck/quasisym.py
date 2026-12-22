"""Confinement-relevant check. Follow one field line per flux surface, fit |B| along it as a function of the straight
field-line angles, and measure how much of |B| breaks quasi-symmetry (any toroidal mode n != 0 of a QA field).
Along a line |B|(phi_B) = sum B_mn cos(m*iota*phi_B - n*phi_B + a): the Boozer angle on a vacuum surface is phi_B = 2 pi * chi/G,
chi = int B dl. The spectrum of |B| against chi therefore gives the Boozer amplitudes directly."""
import sys
from closed_loop import *
def follow(X,T,I,R0,turns=120,n=64):
    X,T,I=map(jnp.asarray,(X,T,I)); h=2*np.pi/n
    def f(y,ph):
        R,Z=y[:,0],y[:,1]; p=jnp.stack([R*jnp.cos(ph),R*jnp.sin(ph),Z],1); d=p[:,None,None]-X[None]; r3=(d**2).sum(-1)**1.5
        B=MU0/4/jnp.pi*jnp.einsum('c,ncqk->nk',I,jnp.cross(T[None],d)/r3[...,None])/X.shape[1]
        BR=B[:,0]*jnp.cos(ph)+B[:,1]*jnp.sin(ph); BP=-B[:,0]*jnp.sin(ph)+B[:,1]*jnp.cos(ph); b2=(B**2).sum(1)
        return jnp.stack([R*BR/BP,R*B[:,2]/BP,R*b2/BP],1), jnp.sqrt(b2)
    def st(y,k):
        ph=k*h; k1,b=f(y,ph);k2,_=f(y+h/2*k1,ph+h/2);k3,_=f(y+h/2*k2,ph+h/2);k4,_=f(y+h*k3,ph+h)
        return y+h/6*(k1+2*k2+2*k3+k4),(y[:,2],b,y[:,0],y[:,1])
    y0=jnp.stack([jnp.asarray(R0),0*jnp.asarray(R0),0*jnp.asarray(R0)],1)
    _,o=jax.jit(lambda y:jax.lax.scan(st,y,jnp.arange(n*turns)))(y0); return [np.asarray(v) for v in o]
def qs_error(chi,b,turns):
    """returns iota, rms(non-QA part)/mean B for one line"""
    ph=np.abs(chi)*2*np.pi*turns/abs(chi[-1])*(1-1/len(chi)); M=range(0,5); N=range(-20,21)
    win=np.hanning(len(b))
    def basis(io):
        c=[(m,k) for m in M for k in N if (m>0 or k>=0)]
        A=np.concatenate([[np.cos((m*io-k)*ph),np.sin((m*io-k)*ph)] for m,k in c]).T; return c,A
    def res(io):
        c,A=basis(io); Aw=A*win[:,None]; x=np.linalg.lstsq(Aw,b*win,rcond=1e-6)[0]; return np.linalg.norm(Aw@x-b*win),c,x
    # iota: strongest non-integer line in the spectrum is (m=1,n=0)
    ios=np.linspace(0.30,0.55,4001); z=np.abs(np.exp(-1j*np.outer(ios,ph))@((b-b.mean())*win)); io=ios[z.argmax()]
    r,c,x=res(io); amp=x.reshape(-1,2); p=(amp**2).sum(1)/2
    bad=np.sqrt(sum(q for (m,k),q in zip(c,p) if k!=0)); return io,bad/b.mean(),r/np.linalg.norm(b*win)
if __name__=="__main__":
    sig,first,count=float(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); turns=100; edge=surface(8,64).gamma()[0][:,0].max()
    R0=np.array([1.17,1.22,edge-0.03]); L6,LT6=loop_xt(nq=60)
    def report(tag,X,T,I):
        chi,b,R,Z=follow(X,T,I,R0,turns); out=[qs_error(chi[:,j],b[:,j],turns) for j in range(len(R0))]
        print("%g %d %-14s"%(sig,smp,tag)," ".join("%.3f %.2e %.0e  "%o for o in out),flush=True)
    smp=-1
    if first==0: report("perfect",X[:,::2],T[:,::2],I)
    for smp in range(first,first+count):
        g_,dg=Errors(X,seed=100+smp).sample(sig); report("uncorrected",X[:,::2]+g_[:,::2],T[:,::2]+dg[:,::2],I)
        for lab,kw in (("rigid+loops",{}),("loops-only",dict(rigid=False)),("rigid-only",dict(shims=False))):
            x,t,i,l,_=run(X+g_,T+dg,3e-4,nit=2,**kw)
            report(lab,np.concatenate([x[:,::2],L6]),np.concatenate([t[:,::2],LT6]),np.concatenate([i,l*ref]))
