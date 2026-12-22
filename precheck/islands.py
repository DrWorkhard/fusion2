"""Poincare picture of surveyed-only vs. aimed current correction for one stored case of holdout.py"""
import sys
from poincare import *
f=np.load(sys.argv[1]); x,t,y=f["x"],f["t"],f["y"]; e=slice(None,None,2); L6,LT6=loop_xt(nq=60)
s=surface(8,64).gamma()[0]; Rp=s[:,0].max(); rz0=np.stack([np.linspace(1.10,Rp-.004,12),np.zeros(12)],1); T_=int(sys.argv[2])
np.savez("results/isl.npz",outline=s[:,[0,2]],perfect=trace(X[:,e],T[:,e],I,rz0,T_),sloppy=trace(x[:,e],t[:,e],I,rz0,T_),
 corrected=trace(np.concatenate([x[:,e],L6]),np.concatenate([t[:,e],LT6]),np.concatenate([I*(1+y[:16]),y[16:]*ref]),rz0,T_))
