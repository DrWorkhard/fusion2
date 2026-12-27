"""Search for spinning rings that hold high pressure and are calm by themselves, and follow one in 3D without a controller.

  python scripts/design_ring.py breed rings.jsonl --minutes 60 --seed 1      # one core; start several with different seeds on the same file
  python scripts/design_ring.py judge                                        # the ring of hamming/ring_design.py, one minute
  python scripts/design_ring.py judge rings.jsonl                            # the best one bred
  python scripts/design_ring.py follow --cells 64 --save ring.npz            # in 3D; goes on from ring.npz if it is there
"""
import argparse
import json
import os
import time

import numpy as np

from hamming.designed_ring import DesignedRing
from hamming.fluid3d import cell_field
from hamming.ring_design import RING, balance, held, round_part, spin_of
from hamming.ring_growth import growth, torn_growth
from hamming.ripples import growth as ripple_growth
from hamming.ripples import surfaces

WHOLE = {1: "tilt", 2: "oval", 3: "triangle"}
SPREAD = dict(pressure=[0.030, 0.024, 0.023, 0.022, 0.027, 0.030, 0.032, 0.032], toroidal=[0.005, 0.012, 0.023, 0.034, 0.047, 0.063, 0.079],
              spin=[0.06, 0.06, 0.08, 0.15], middle=0.15, field=0.06, height=0.05, flux=0.008)      # typical changes


def judge(ring, bar=-np.inf):
    """Score and findings. Cheap checks come first; a ring that falls below `bar` is not checked further, so that some findings are missing.

    The score is the held pressure, less a price for much motion and for everything that grows faster than its margin.
    """
    table = balance(ring)
    if table is None:
        return -9.0, {}
    pressure, motion = held(table)
    found = dict(held=pressure, motion=motion)
    score = pressure - 0.7 * max(0, motion - 0.22)
    try:
        layers = surfaces(round_part(table))[::3]
    except (IndexError, ValueError):       # no closed surfaces near the edge
        return score - 3, found
    ripples = np.array([ripple_growth(layer, float(spin_of(ring, layer["depth"]))) for layer in layers])
    found["ripples"] = float(ripples.max())
    ripples = np.clip(ripples - 0.02, 0, 0.98)
    score -= 0.5 * ripples.max() + 0.15 * ripples.sum()
    # the tilt comes last since it takes longest; margins from comparing with 3D
    for name, check, margin in (("oval", lambda: growth(table, 2).real, -0.03), ("triangle", lambda: growth(table, 3).real, -0.03),
                                ("torn triangle", lambda: torn_growth(table, 3), -0.15), ("torn oval", lambda: torn_growth(table, 2), -0.05),
                                ("tilt", lambda: growth(table, 1).real, -0.02)):
        if score < bar:
            return score - 0.25, found
        found[name] = check()
        score -= 2 * max(0, found[name] - margin)
    return score, found


def unpack(numbers):
    ring, at = {}, 0
    for key, value in SPREAD.items():
        n = np.size(value)
        ring[key] = list(numbers[at:at + n]) if np.ndim(value) else float(numbers[at])
        at += n
    ring["pressure"] = np.maximum(ring["pressure"], 0.02).tolist()
    ring["toroidal"] = np.maximum.accumulate(np.maximum(ring["toroidal"], 1e-3)).tolist()
    ring["height"] = float(np.clip(ring["height"], 0.7, 1.2))
    return ring


def pack(ring):
    return np.concatenate([np.atleast_1d(ring[key]) for key in SPREAD])


def read(name):
    """Best first."""
    if not os.path.exists(name):
        return []
    with open(name) as f:
        return sorted(map(json.loads, f), key=lambda entry: -entry["score"])


def breed(name, minutes, seed):
    rng, spread, end = np.random.default_rng([seed, int(time.time())]), pack(SPREAD), time.time() + 60 * minutes
    while time.time() < end:
        best = read(name)[:16]
        if len(best) < 16:
            child, bar = pack(RING) + spread * rng.normal(size=len(spread)) * (rng.random(len(spread)) < 0.6) * bool(best), 0.05
        else:
            a, b, c = (pack(best[rng.integers(n)]["ring"]) for n in (5, 16, 16))
            child, bar = a + rng.choice([0.4, 0.8]) * (b - c), max(0.05, best[-1]["score"] - 0.04)
            child += spread * rng.normal(size=len(spread)) * (rng.random(len(spread)) < 0.4) * rng.choice([0.3, 0.8])
        ring = unpack(child)
        score, found = judge(ring, bar)
        with open(name, "a") as f:
            f.write(json.dumps(dict(score=score, **found, ring=ring)) + "\n")


def deformations(ring):
    """Radial field with one, two and three waves around the axis, over the vertical field."""
    f = cell_field(ring.b)
    turn = ring.cos + 1j * ring.sin
    radial = (f[0] * ring.cos + f[1] * ring.sin) * ring.core
    inner = ring.edges_r[:-1] < 1
    sizes = [2 * (abs(ring._columns((radial * turn ** -n).real) + 1j * ring._columns((radial * turn ** -n).imag)) ** 2)[inner].mean() for n in WHOLE]
    return np.sqrt(np.array(sizes) / (f[2] ** 2)[ring.core].mean())


def kick(ring, size):
    """Push in every direction with one, two and three waves; size: mean speed."""
    rng, (x, y, z) = np.random.default_rng(3), ring.box.cells
    v = np.zeros((3,) + x.shape)
    for n in WHOLE:
        for c in range(3):
            for part in (1, 2 * z):
                v[c] += ((x + 1j * y) ** n * complex(*rng.normal(size=2))).real * part * 2 ** (n / 2)
    v *= np.exp(-2 * (x * x + y * y + z * z))
    ring.u = ring.u.copy()
    ring._change(ring.u[0] * v * size / np.sqrt((v ** 2).sum(0)[ring.core].mean()))


def follow(ring, cells, settle, duration, size, name):
    plasma = DesignedRing(ring, cells)
    if name and os.path.exists(name):
        plasma.load(name)
    while plasma.time < settle + duration - 1e-6:
        plasma.step()
        if plasma.time < settle + 1e-6:
            if plasma.steps % 5 == 0:
                plasma.make_round()
            if abs(plasma.time - settle) < 1e-6:
                plasma.make_round()
                kick(plasma, size)
        if plasma.steps % 50 == 0:
            now = plasma.measure()
            print(f"t {plasma.time - settle:5.1f}  held {now['net'] / now['coil']:.3f}  motion/heat {plasma.motion_share():.2f}  "
                  + "  ".join(f"{w} {100 * a:.3f} %" for w, a in zip(WHOLE.values(), deformations(plasma))), flush=True)
            if name:
                plasma.save(name)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", choices=("breed", "judge", "follow"))
    parser.add_argument("rings", nargs="?", help="file with bred rings")
    parser.add_argument("--minutes", type=float, default=60)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--rank", type=int, default=0, help="which of the bred rings, 0 for the best")
    parser.add_argument("--cells", type=int, default=64, help="across the can")
    parser.add_argument("--settle", type=float, default=16, help="Alfven times until the kick")
    parser.add_argument("--time", type=float, default=80, help="Alfven times after it")
    parser.add_argument("--kick", type=float, default=0.02)
    parser.add_argument("--save")
    args = parser.parse_args()
    if args.what == "breed":
        return breed(args.rings, args.minutes, args.seed)
    ring = read(args.rings)[args.rank]["ring"] if args.rings else RING
    if args.what == "judge":
        score, found = judge(ring)
        print(f"score {score:.3f}  " + "  ".join(f"{k} {v:.3f}" for k, v in found.items()))
    else:
        follow(ring, args.cells, args.settle, args.time, args.kick, args.save)


if __name__ == "__main__":
    main()
