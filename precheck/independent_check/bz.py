import sys; which,seed=sys.argv[1],sys.argv[2]
import time; t0=time.time()
from closed_loop import *
from simsopt.geo import CurveXYZFourier,SurfaceXYZTensorFourier,BoozerSurface,Volume,SurfaceRZFourier,boozer_surface_residual
from simsopt.field import Coil,Current
f=np.load("results/corr_0.003_0.25_%s.npz"%seed); y=f["y"] if which=="aim" else np.zeros(112); xx=X if which=="perf" else f["x"]
def cv(p,order):
    n=len(p); F=np.fft.rfft(p,axis=0)/n; c=CurveXYZFourier(120 if order>1 else 24,order); d=[]
    for k in range(3):
        d.append(F[0,k].real)
        for o in range(1,order+1): d+= [-2*F[o,k].imag,2*F[o,k].real]
    c.x=np.array(d); return c
co=[Coil(cv(p,30),Current(i)) for p,i in zip(xx,I*(1+y[:16]))]+([Coil(cv(p,1),Current(l*ref)) for p,l in zip(LX,y[16:])] if which=="aim" else [])
print(which,seed,"curve fit err",np.abs(co[3].curve.gamma()-xx[3]).max())
bs=BiotSavart(co)
WOUT=VMEC.replace("input.LandremanPaul2021_QA","wout_LandremanPaul2021_QA_lowres.nc")
M,N=4,10; ph=np.linspace(0,1,36,endpoint=False); th=np.linspace(0,1,14,endpoint=False)
g=SurfaceRZFourier.from_wout(WOUT,s=.5,quadpoints_phi=ph,quadpoints_theta=th)
s_=SurfaceXYZTensorFourier(mpol=M,ntor=N,stellsym=False,nfp=1,quadpoints_phi=ph,quadpoints_theta=th); s_.least_squares_fit(g.gamma())
V=Volume(s_); G0=-MU0*I.sum() if False else MU0*np.abs(I).sum()
bs.set_points(s_.gamma().reshape(-1,3)); sg=np.sign((bs.B().reshape(s_.gamma().shape)*s_.gammadash1()).sum()); 
b=BoozerSurface(bs,s_,V,V.J(),constraint_weight=100.)
r=b.minimize_boozer_penalty_constraints_ls(tol=1e-9,maxiter=12,constraint_weight=100.,iota=.42,G=sg*G0,method="manual")
res=boozer_surface_residual(s_,r["iota"],r["G"],bs,derivatives=0)[0]
s2=SurfaceXYZTensorFourier(mpol=M,ntor=N,stellsym=False,nfp=1,quadpoints_phi=np.linspace(0,1,80,endpoint=False),quadpoints_theta=np.linspace(0,1,32,endpoint=False)); s2.x=s_.x
bs.set_points(s2.gamma().reshape(-1,3)); mb=np.linalg.norm(bs.B(),axis=1).reshape(80,32); C=np.abs(np.fft.fft2(mb/mb.mean())/mb.size)**2; n=np.abs(np.fft.fftfreq(80,1/80))
print("BOOZER %s %s iota %.4f G/G0 %.5f resid rms %.1e Rout %.4f | all %.2e long %.2e  (%.0fs)"%(which,seed,r["iota"],r["G"]/G0,np.sqrt((res**2).mean()),s2.gamma()[0,:,0].max(),np.sqrt(C[(n>0)&(n<=20)].sum()),np.sqrt(C[(n>0)&(n<=10)].sum()),time.time()-t0),flush=True)
o=np.sqrt(2*C); fr=np.fft.fftfreq(80,1/80).astype(int); ix=[(-o[i,j],j,fr[i]) for i in range(80) for j in range(5) if 0<abs(fr[i])<=10]; print(sorted(ix)[:4])
