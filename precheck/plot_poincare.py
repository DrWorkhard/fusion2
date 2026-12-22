"""Three-panel Poincare plot from a poincare_*.npz file."""
import sys,numpy as np,matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
d=np.load(sys.argv[1]); f,ax=plt.subplots(1,3,figsize=(10,4.6),sharey=True,sharex=True)
for a,k,t in zip(ax,("perfect","sloppy","corrected"),sys.argv[3:6]):
    p=d[k]; o=d["outline"]; a.plot(*np.vstack([o,o[:1]]).T,color="#2a6fdb",lw=1)
    for j in range(p.shape[1]): a.plot(p[:,j,0],p[:,j,1],".",ms=1.6,color="#333")
    a.set_aspect("equal"); a.set_title(t,fontsize=11); a.set_xlabel("R / m"); a.set_xlim(.55,1.4)
ax[0].set_ylabel("Z / m"); f.tight_layout(); f.savefig(sys.argv[2],dpi=170)
