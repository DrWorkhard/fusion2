"""Optimise the main coils for the reference plasma and save them as data/coils.json."""
import argparse

import numpy as np
from scipy.optimize import minimize
from simsopt.field import BiotSavart, Current, coils_via_symmetries
from simsopt.geo import (CurveCurveDistance, CurveLength, CurveSurfaceDistance, LpCurveCurvature,
                         MeanSquaredCurvature, SurfaceRZFourier, create_equally_spaced_curves)
from simsopt.objectives import QuadraticPenalty, SquaredFlux

from hamming.geometry import DATA, VMEC_INPUT

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--unique-coils", type=int, default=4, help="symmetry turns 4 into 16 coils")
parser.add_argument("--mean-length", type=float, default=4.6)
parser.add_argument("--plasma-distance", type=float, default=0.18)
parser.add_argument("--max-curvature", type=float, default=6.0)
parser.add_argument("--output", default=DATA / "coils.json")
args = parser.parse_args()

surface = SurfaceRZFourier.from_vmec_input(str(VMEC_INPUT), range="half period", nphi=32, ntheta=32)
curves = create_equally_spaced_curves(args.unique_coils, surface.nfp, stellsym=True, R0=1.0, R1=0.5, order=12,
                                      numquadpoints=120)
currents = [Current(1.0) * 1e5 for _ in curves]
currents[0].fix_all()  # otherwise all currents could shrink to zero
coils = coils_via_symmetries(curves, currents, surface.nfp, True)
field = BiotSavart(coils)
field.set_points(surface.gamma().reshape(-1, 3))

total_length = sum(CurveLength(c) for c in curves)
coil_distance = CurveCurveDistance([c.curve for c in coils], 0.08, num_basecurves=len(curves))
plasma_distance = CurveSurfaceDistance(curves, surface, args.plasma_distance)
objective = (SquaredFlux(surface, field, definition="normalized")
             + 1e-3 * QuadraticPenalty(total_length, len(curves) * args.mean_length, "max")
             + 10 * coil_distance
             + 10 * plasma_distance
             + 1e-6 * sum(LpCurveCurvature(c, 2, args.max_curvature) for c in curves)
             + 1e-6 * sum(QuadraticPenalty(MeanSquaredCurvature(c), 6, "max") for c in curves))


def value_and_gradient(x):
    objective.x = x
    return objective.J(), objective.dJ()


result = minimize(value_and_gradient, objective.x, jac=True, method="L-BFGS-B", tol=1e-15,
                  options={"maxiter": 600, "maxcor": 300})
objective.x = result.x
b = field.B().reshape(surface.normal().shape)
normal = (b * surface.unitnormal()).sum(2) / np.linalg.norm(b, axis=2)
print(f"iterations {result.nit}, rms normal field {np.sqrt((normal**2).mean()):.2e}")
print(f"coil to coil {coil_distance.shortest_distance():.3f}, coil to plasma {plasma_distance.shortest_distance():.3f}")
field.save(str(args.output))
