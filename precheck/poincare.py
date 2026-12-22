"""Field-line picture: perfect coils, sloppy coils, sloppy coils after the correction loop.
Follows field lines with RK4 in the toroidal angle, all lines at once."""
import sys
from closed_loop import *
@jax.jit
def step(rz,ph,h,X,T,I):
    def f(rz,ph):
        R,Z=rz[:,0],rz[:,1]; p=jnp.stack([R*jnp.cos(ph),R*jnp.sin(ph),Z],1)
        d=p[:,None,None]-X[None]; r3=(d**2).sum(-1)**1.5
        B=MU0/4/jnp.pi*jnp.einsum('c,ncqk->nk',I,jnp.cross(T[None],d)/r3[...,None])/X.shape[1]
        BR=B[:,0]*jnp.cos(ph)+B[:,1]*jnp.sin(ph); BP=-B[:,0]*jnp.sin(ph)+B[:,1]*jnp.cos(ph)
        return jnp.stack([R*BR/BP,R*B[:,2]/BP],1)
    k1=f(rz,ph);k2=f(rz+h/2*k1,ph+h/2);k3=f(rz+h/2*k2,ph+h/2);k4=f(rz+h*k3,ph+h)
    return rz+h/6*(k1+2*k2+2*k3+k4)
def trace(X,T,I,rz0,turns,n=48):
    X,T,I=map(jnp.asarray,(X,T,I)); h=2*np.pi/n
    @jax.jit
    def turn(rz): return jax.lax.fori_loop(0,n,lambda i,r:step(r,i*h,h,X,T,I),rz)
    _,out=jax.lax.scan(lambda r,_:(lambda q:(q,q))(turn(r)),jnp.asarray(rz0),None,length=turns)
    return np.asarray(out)                                                   # turns, lines, 2
if __name__=="__main__":
    sig=float(sys.argv[1]); turns=int(sys.argv[2]); seed=int(sys.argv[3])
    ax_s=surface(8,64).gamma()[0]; Rm,Rp=ax_s[:,0].min(),ax_s[:,0].max()
    rz0=np.stack([np.linspace(1.10,Rp-0.004,12),np.zeros(12)],1)
    E=Errors(X,seed=seed); g_,dg=E.sample(sig)
    e=slice(None,None,2); L6,LT6=loop_xt(nq=60)
    res={"outline":ax_s[:,[0,2]],"perfect":trace(X[:,e],T[:,e],I,rz0,turns),"sloppy":trace((X+g_)[:,e],(T+dg)[:,e],I,rz0,turns)}
    x,t,i,l,r=run(X+g_,T+dg,3e-4); print("rms after",r,"max loop",np.abs(l).max())
    res["corrected"]=trace(np.concatenate([x[:,e],L6]),np.concatenate([t[:,e],LT6]),np.concatenate([i,l*ref]),rz0,turns)
    np.savez("poincare_%g_%d.npz"%(sig,seed),**res)
    for q in ("perfect","sloppy","corrected"):
        a=res[q]; print(q,"lines confined:",int(np.isfinite(a).all((0,2)).sum() and ((np.abs(a[-1,:,1])<0.6)&(np.abs(a[-1,:,0]-1)<0.6)).sum()),"/12")
