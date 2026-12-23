"""Does a design still work when it is hot, and after an imprecise build?

Raises the pressure, adds the plasma's own current, then follows alphas. Badly built coils are moved rigidly, once to
their best geometric fit (surveyed) and once to match the field inside the plasma (realigned). The plasma field is kept.
"""
import argparse

import numpy as np

from hamming.alphas import AlphaTracer
from hamming.designs import load_design
from hamming.errors import imprecise_build, realign, survey
from hamming.plasma import Plasma

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("design", help="name of a file in data/designs, without .json")
parser.add_argument("--pressure", type=float, default=3e5, help="central pressure [Pa]")
parser.add_argument("--flux", type=float, default=45.9, help="toroidal flux of the plasma [Wb]")
parser.add_argument("--particles", type=int, default=300)
parser.add_argument("--duration", type=float, default=0.01, help="time to follow each particle [s]")
parser.add_argument("--error", type=float, default=0.05, help="coil error, standard deviation per axis [m]")
parser.add_argument("--builds", type=int, nargs="*", default=[], help="random seeds of the builds to try")
args = parser.parse_args()

boundary, nfp, coils = load_design(args.design)
tracer = AlphaTracer(boundary, nfp, coils, particles=args.particles)
plasma = Plasma(tracer, coils, args.flux)
plasma.solve(args.pressure, iterations=20, ramp=15, relaxation=0.3, log=lambda line: print(line, flush=True))
plasma.solve(args.pressure, iterations=15, ramp=1, relaxation=0.15)
print(f"final: {plasma.summary()}, last change of the field {1e3 * plasma.change:.1f} mT")
if plasma.change > 1e-3:
    raise SystemExit("not converged")
tracer.launch(plasma.grid)


def loss(grid):
    lost = tracer.follow(grid, args.duration)
    times = [t for t in (0.003, 0.01, 0.03, 0.1) if t < args.duration] + [args.duration]
    return ", ".join(f"{100 * (lost < t).mean():.1f} % in {1e3 * t:.0f} ms" for t in times)


print(f"perfect coils: lost {loss(plasma.grid)}", flush=True)
if args.builds:
    inside = np.flatnonzero(tracer.edge.ravel() < 0)
    at = tracer.nodes[:, np.random.default_rng(0).choice(inside, 1000, replace=False)].T.astype(float)
for seed in args.builds:
    surveyed = survey(imprecise_build(coils, args.error, 0.25, seed), coils)
    realigned, moves = realign(surveyed, coils, at)
    print(f"build {seed}: surveyed {loss(plasma.total(tracer.grid(surveyed)))}; "
          f"realigned {loss(plasma.total(tracer.grid(realigned)))}, largest move {np.abs(moves).max():.2f} m", flush=True)
