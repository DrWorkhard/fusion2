"""Stage 2: optimise 16 modular coils (4 unique) for the Landreman-Paul QA plasma (R=1 m)."""
import sys, numpy as np
from scipy.optimize import minimize
from simsopt.field import BiotSavart, Current, coils_via_symmetries
from simsopt.geo import (SurfaceRZFourier, create_equally_spaced_curves, CurveLength,
    CurveCurveDistance, CurveSurfaceDistance, MeanSquaredCurvature, LpCurveCurvature)
from simsopt.objectives import SquaredFlux, QuadraticPenalty
from simsopt import save

vmec_input, out = sys.argv[1:3]
# optional design variant: number of unique coils, mean length, min coil-plasma distance, max curvature
nc, Lmax, dmin, kmax = [t(v) for t, v in zip((int, float, float, float), (sys.argv[3:] or (4, 4.6, .18, 6.)))]
s = SurfaceRZFourier.from_vmec_input(vmec_input, range="half period", nphi=32, ntheta=32)
order = 12
curves = create_equally_spaced_curves(nc, s.nfp, stellsym=True, R0=1.0, R1=0.5, order=order, numquadpoints=120)
cur = [Current(1.0) * 1e5 for _ in range(nc)]
cur[0].fix_all()
coils = coils_via_symmetries(curves, cur, s.nfp, True)
bs = BiotSavart(coils); bs.set_points(s.gamma().reshape((-1, 3)))
Jf = SquaredFlux(s, bs, definition="normalized")
Jl = [CurveLength(c) for c in curves]
J = (Jf + 1e-3 * QuadraticPenalty(sum(Jl), nc * Lmax, "max")
     + 10 * CurveCurveDistance([c.curve for c in coils], 0.08, num_basecurves=nc)
     + 10 * CurveSurfaceDistance(curves, s, dmin)
     + 1e-6 * sum(LpCurveCurvature(c, 2, kmax) for c in curves)
     + 1e-6 * sum(QuadraticPenalty(MeanSquaredCurvature(c), 6, "max") for c in curves))
def fun(x):
    J.x = x
    return J.J(), J.dJ()
r = minimize(fun, J.x, jac=True, method="L-BFGS-B", options=dict(maxiter=600, maxcor=300), tol=1e-15)
B = bs.B().reshape(s.normal().shape); n = s.unitnormal()
print("iters", r.nit, "flux", Jf.J(), "rms Bn/B", np.sqrt(np.mean((np.sum(B*n,2)/np.linalg.norm(B,axis=2))**2)))
print("lengths", [round(l.J(),2) for l in Jl], "currents", [c.get_value() for c in cur])
print("min coil-coil", CurveCurveDistance([c.curve for c in coils],0.1).shortest_distance(),
      "min coil-plasma", CurveSurfaceDistance(curves,s,0.1).shortest_distance(), "maxkappa", max(c.kappa().max() for c in curves))
bs.save(out)
