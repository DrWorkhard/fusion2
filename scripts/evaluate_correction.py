"""Compare the corrections on random imprecise builds of the reference design.

Prints the long-wave symmetry error in percent, on the surfaces the aimed correction was fitted to and on held-out ones.
"""
import argparse

import numpy as np

from hamming.correction import Corrector
from hamming.errors import imprecise_build, survey
from hamming.symmetry import FITTED_SURFACES, HELD_OUT_SURFACES, symmetry_error

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--sigma", type=float, default=0.003, help="coil error per axis, in units of R")
parser.add_argument("--correlation-length", type=float, default=0.25)
parser.add_argument("--builds", type=int, default=8)
parser.add_argument("--first-build", type=int, default=0, help="run disjoint ranges in parallel")
args = parser.parse_args()

corrector = Corrector()
results = {}


def record(name, coils, settings=None):
    errors = [100 * symmetry_error(corrector.amplitudes(coils, settings, surfaces=s))
              for s in (FITTED_SURFACES, HELD_OUT_SURFACES)]
    results.setdefault(name, []).append(errors)
    print(f"{name:40s} fitted {errors[0]:.4f}  held out {errors[1]:.4f}", flush=True)


record("perfect", corrector.design)
for build in range(args.first_build, args.first_build + args.builds):
    print(f"build {build}")
    rng = np.random.default_rng(build)
    built = imprecise_build(corrector.design, args.sigma, args.correlation_length, seed=100 + build)
    surveyed = survey(built, corrector.design)
    record("as built", built)
    record("surveyed", surveyed)
    record("surveyed + conventional", surveyed, corrector.conventional(surveyed, rng))
    record("surveyed + aimed", surveyed, corrector.aimed(surveyed, rng))
    aligned = corrector.field_guided_alignment(built, rng)
    record("field-guided alignment", aligned)
    record("field-guided alignment + aimed", aligned, corrector.aimed(aligned, rng))

print("\nmedian")
for name, errors in results.items():
    fitted, held_out = np.median(errors, axis=0)
    print(f"{name:40s} fitted {fitted:.3f}  held out {held_out:.3f}")
