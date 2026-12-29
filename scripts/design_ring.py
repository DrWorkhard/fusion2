"""Search for spinning rings that hold high pressure and are calm by themselves, and follow one in 3D without a controller.

  python scripts/design_ring.py judge                                        # is the ring of hamming/ring_design.py calm? two minutes on four cores
  python scripts/design_ring.py improve better.json --rounds 5               # colder edge, more pressure; ten minutes a round; goes on from better.json
  python scripts/design_ring.py judge better.json
  python scripts/design_ring.py follow better.json --cells 64 --save run.npz # in 3D; goes on from run.npz if it is there
  python scripts/design_ring.py follow better.json --athena /tmp/athena/bin/athena    # with Athena++ (scripts/athena/build.sh), sharper: the stricter test
"""
import argparse
import json
import os
from multiprocessing import Pool

import numpy as np

from hamming.athena_ring import AthenaRing
from hamming.designed_ring import DesignedRing
from hamming.fluid3d import cell_field
from hamming.ring_design import RING, balance
from hamming.ring_search import CHECKED, DEPTHS, distinct, improve, overview, score
from hamming.ring_search import deformations as all_deformations

WHOLE = {1: "tilt", 2: "oval", 3: "triangle", 4: "square"}
WAVES = 1, 2, 3        # kicked and watched in 3D


def report(points, seen, found):
    rippling, steeper = seen[3 + 2 * len(DEPTHS):].reshape(2, len(CHECKED)).max(1)
    print(f"score {points:.3f}  held {seen[0]:.3f}  motion {seen[1]:.3f}  edge {seen[2]:.2f}  ripples {rippling:.3f}  steeper {steeper:.3f}  "
          + "  ".join(f"{WHOLE.get(n, n)}{gas} {w.real:.3f}" for n, gas, w, _ in found[:8]), flush=True)


def deformations(ring):
    """Radial field with one, two and three waves around the axis, over the vertical field."""
    f = cell_field(ring.b)
    turn = ring.cos + 1j * ring.sin
    radial = (f[0] * ring.cos + f[1] * ring.sin) * ring.core
    r = ring.edges_r[:-1]
    sizes = []
    for n in WAVES:
        seen = (r < 1) & (r > (n > 1) * 1.5 * ring.box.h)      # the few cells around the axis cannot tell two or three waves from one
        sizes.append(2 * (abs(ring._columns((radial * turn ** -n).real) + 1j * ring._columns((radial * turn ** -n).imag)) ** 2)[seen].mean())
    return np.sqrt(np.array(sizes) / (f[2] ** 2)[ring.core].mean())


def kick(ring, size):
    """Push in every direction with one, two and three waves; size: mean speed."""
    rng, (x, y, z) = np.random.default_rng(3), ring.box.cells
    v = np.zeros((3,) + x.shape)
    for n in WAVES:
        for c in range(3):
            for part in (1, 2 * z):
                v[c] += ((x + 1j * y) ** n * complex(*rng.normal(size=2))).real * part * 2 ** (n / 2)
    v *= np.exp(-2 * (x * x + y * y + z * z))
    ring.u = ring.u.copy()
    ring._change(ring.u[0] * v * size / np.sqrt((v ** 2).sum(0)[ring.core].mean()))


def follow(ring, cells, settle, duration, size, name, athena):
    plasma, each = (AthenaRing(ring, cells, athena), 1) if athena else (DesignedRing(ring, cells), 5)
    if name and os.path.exists(name):
        plasma.load(name)
    kicked = plasma.time > settle
    while plasma.time < settle + duration - 1e-3:
        plasma.step()
        if not kicked and plasma.steps % each == 0:
            plasma.make_round()
            if plasma.time > settle - 1e-3:
                kick(plasma, size)
                kicked = True
        if plasma.steps % (10 * each) == 0:
            now = plasma.measure()
            print(f"t {plasma.time - settle:5.1f}  held {now['net'] / now['coil']:.3f}  motion/heat {plasma.motion_share():.2f}  "
                  + "  ".join(f"{w} {100 * a:.3f} %" for w, a in zip(WHOLE.values(), deformations(plasma))), flush=True)
            if name:
                plasma.save(name)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", choices=("judge", "improve", "follow"))
    parser.add_argument("ring", nargs="?", help="JSON file; the ring of hamming/ring_design.py if there is none")
    parser.add_argument("--rounds", type=int, default=5)
    parser.add_argument("--cores", type=int, default=4)
    parser.add_argument("--cells", type=int, default=64, help="across the can")
    parser.add_argument("--settle", type=float, default=16, help="Alfven times until the kick")
    parser.add_argument("--time", type=float, default=80, help="Alfven times after it")
    parser.add_argument("--kick", type=float, default=0.02)
    parser.add_argument("--save")
    parser.add_argument("--athena", help="the program that scripts/athena/build.sh made; then the 3D run uses it")
    parser.add_argument("--step", type=float, default=0.4, help="first change per round, in typical changes")
    parser.add_argument("--verbose", action="store_true", help="show every try")
    args = parser.parse_args()
    ring = RING
    if args.ring and (os.path.exists(args.ring) or args.what != "improve"):
        with open(args.ring) as f:
            ring = json.load(f)
    if args.what == "follow":
        return follow(ring, args.cells, args.settle, args.time, args.kick, args.save, args.athena)
    with Pool(args.cores) as pool:
        if args.what == "judge":
            seen, found = overview(ring, balance(ring)), all_deformations(pool, ring)
            return report(score(seen, [d[2].real for d in distinct(found)]), seen, found)
        for better, *findings in improve(pool, ring, args.rounds, args.step, args.verbose):
            report(*findings)
            if args.ring:
                with open(args.ring, "w") as f:
                    json.dump(better, f)


if __name__ == "__main__":
    main()
