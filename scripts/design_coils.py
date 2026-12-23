"""Optimise coils for a hot plasma: alternate between the plasma and a few Gauss-Newton steps on the coils.

The pressure rises whenever the design copes with the present one. One round takes about 30 s on 4 cores.
"""
import argparse

import numpy as np

from hamming.alphas import AlphaTracer
from hamming.coil_design import CoilDesign, Limits
from hamming.designs import build_design, read_design, save_design
from hamming.plasma import Plasma

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("start", help="design to start from, a file in data/designs without .json")
parser.add_argument("result", help="name of the new design, saved after every round")
parser.add_argument("--rounds", type=int, default=40)
parser.add_argument("--pressure", type=float, nargs=3, default=[3.5e4, 3e5, 3.5e4], help="first, last and step [Pa]")
parser.add_argument("--flux", type=float, default=45.9, help="toroidal flux of the plasma [Wb]")
parser.add_argument("--twist", type=float, nargs=2, default=Limits.twist)
parser.add_argument("--force", type=float, default=Limits.force, help="limit [MN/m]")
parser.add_argument("--length", type=float, default=Limits.coil_length, help="limit for all coils together [m]")
args = parser.parse_args()

design = read_design(args.start)
limits = Limits(twist=tuple(args.twist), force=args.force, coil_length=args.length)
pressure, last, step = args.pressure
plasma = coils = None
for k in range(args.rounds):
    boundary, nfp, built = build_design(design)
    previous, plasma = plasma, Plasma(AlphaTracer(boundary, nfp, built, particles=1), built, args.flux)
    if previous is None:
        plasma.solve(pressure, iterations=10, ramp=8)
    else:
        plasma.inherit(previous).solve(pressure, iterations=1, ramp=1)
    if coils is None:
        coils = CoilDesign(nfp, design["coils"], design["currents"], limits, helicity=abs(plasma.helicity))
    print(f"round {k}, {pressure:.2e} Pa\n  plasma: {plasma.summary()}", flush=True)
    cost = coils.improve(plasma)
    print(f"  coils:  {coils.summary()}, cost {cost:.2f}", flush=True)
    design = {"source": f"own design, optimised at {pressure:.2e} Pa and {args.flux} Wb with scripts/design_coils.py",
              "nfp": nfp, "edge": plasma.edge(), "coils": np.round(coils.series, 6).tolist(),
              "currents": np.round(coils.currents, 1).tolist()}
    save_design(args.result, design)
    if cost < 0.6 * (1 + pressure / 5e5) and plasma.torn[:8].sum() <= 2:
        pressure = min(pressure + step, last)
