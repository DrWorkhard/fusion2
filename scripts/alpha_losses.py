"""Alpha losses of a design for growing coil errors, after the coils have been surveyed and aligned."""
import argparse

import numpy as np

from hamming.alphas import AlphaTracer
from hamming.designs import load_design
from hamming.errors import imprecise_build, survey

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("design", help="name of a file in data/designs, without .json")
parser.add_argument("--errors", type=float, nargs="+", default=[0.05, 0.1], help="standard deviation per axis [m]")
parser.add_argument("--builds", type=int, default=4)
parser.add_argument("--particles", type=int, default=300)
parser.add_argument("--duration", type=float, default=0.005, help="time to follow each particle [s]")
args = parser.parse_args()

boundary, nfp, coils = load_design(args.design)
tracer = AlphaTracer(boundary, nfp, coils, particles=args.particles)


def loss(build=None):
    return 100 * np.isfinite(tracer.loss_times(build, args.duration)).mean()


print(f"perfect coils: {loss():.1f} % lost")
for error in args.errors:
    losses = [loss(survey(imprecise_build(coils, error, 0.25, seed), coils)) for seed in range(args.builds)]
    print(f"{100 * error:.0f} cm error: mean {np.mean(losses):.1f} %, worst {max(losses):.1f} % lost", flush=True)
