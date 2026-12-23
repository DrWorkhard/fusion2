"""Does a design still work when it is hot? Raises the pressure, adds the plasma's own current, then follows alphas."""
import argparse

import numpy as np

from hamming.alphas import AlphaTracer
from hamming.designs import load_design
from hamming.plasma import Plasma

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("design", help="name of a file in data/designs, without .json")
parser.add_argument("--pressure", type=float, default=3e5, help="central pressure [Pa]")
parser.add_argument("--flux", type=float, default=45.9, help="toroidal flux of the plasma [Wb]")
parser.add_argument("--particles", type=int, default=300)
parser.add_argument("--duration", type=float, default=0.01, help="time to follow each particle [s]")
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
lost = tracer.follow(plasma.grid, args.duration)
print(f"{100 * np.isfinite(lost).mean():.1f} % of the alphas lost within {1e3 * args.duration:.0f} ms")
