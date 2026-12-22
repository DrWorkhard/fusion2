"""Does the aimed, current-only correction cheat? Check it on things it was not fitted to:
other flux surfaces, the normal field on the plasma edge, magnetic islands (field-line spread), and without surveying first.
usage: holdout.py sigma ell first count"""
import sys; args=sys.argv[1:]; sys.argv=["x","none"]
import target as tg
from target import *
from scipy.optimize import lsq_linear
sig,ell,first,count=float(args[0]),float(args[1]),int(args[2]),int(args[3])
J=np.zeros((3*LONG.sum()*2,112))
for f in glob.glob("results/jac_*.npz"):
    for k,v in np.load(f).items(): J[:,int(k)]=v
rng=np.random.default_rng(first)
def fix(x,t,cap,noise=2e-5):
    y=np.zeros(112); lim=np.concatenate([np.full(16,.01),np.full(96,cap)])
    for _ in range(3):
        a=amps(x,t,I*(1+y[:16]),y[16:])[:,LONG].ravel(); a=a+noise*rng.standard_normal(a.shape)
        y=lsq_linear(np.vstack([J*lim,1e-5*np.eye(112)]),np.concatenate([-a+J@y,np.zeros(112)]),bounds=(-1,1)).x*lim
    return y
FIT=tg.R0.copy(); OTHER=np.array([1.185,1.245,edge-0.012]); JFIT=tg._tr
def held(x,t,y):
    tg.R0=OTHER; tg._tr=HELD; v=score(amps(x,t,I*(1+y[:16]),y[16:])); tg.R0=FIT; tg._tr=JFIT; return v
import inspect; ns=dict(vars(tg)); ns["R0"]=OTHER; src=inspect.getsource(tg).split("@jax.jit\n")[1].split("def amps")[0]; exec("@jax.jit\n"+src,ns); HELD=ns["_tr"]
def rep(tag,x,t,y):
    f=score(amps(x,t,I*(1+y[:16]),y[16:])); h=held(x,t,y); q=np.linalg.norm(w*(bn(x,t,I*(1+y[:16]))+unit(LX,LT)@y[16:]*ref))
    print("%g %g %d %-12s fit-surf %.2e  held-out %.2e  rmsBn %.2e  dI %.4f loop %.3f"%(sig,ell,smp,tag,f[1],h[1],q,np.abs(y[:16]).max(),np.abs(y[16:]).max()),flush=True)
o=np.zeros(112); smp=-1
if first==0: rep("perfect",X,T,o)
for smp in range(first,first+count):
    g_,dg=Errors(X,length=ell,seed=100+smp).sample(sig); Xe,Te=X+g_,T+dg; Xs,Ts=survey(Xe,Te)
    rep("survey",Xs,Ts,o); y=fix(Xs,Ts,.02); rep("survey+aim2%",Xs,Ts,y)
    rep("noisy x5",Xs,Ts,fix(Xs,Ts,.02,1e-4)); rep("raw+aim2%",Xe,Te,fix(Xe,Te,.02)); rep("raw+aim5%",Xe,Te,fix(Xe,Te,.05))
    np.savez("results/corr_%g_%g_%d.npz"%(sig,ell,smp),x=Xs,t=Ts,y=y)
