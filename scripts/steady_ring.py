"""Hold a spinning plasma ring in a steady state with two controllers that see only the field at the wall, one against the
tilt and one against the oval.

  python scripts/steady_ring.py learn model.npz                      # teach the controllers, 20 minutes on 4 cores
  python scripts/steady_ring.py run --model model.npz                # follow the ring with them
  python scripts/steady_ring.py run                                  # without them
  python scripts/steady_ring.py run --cells 64 spin_centre=-0.6      # turning like a solid body
  python scripts/steady_ring.py ripples --cells 64                   # growth of infinitely fine ripples, layer by layer
"""
import argparse
import os
import tempfile
from multiprocessing import Pool

import numpy as np

from hamming.ripples import growth, round_part, surfaces
from hamming.steady_ring import COILS, EVERY, ORDER, PUSHES, STEADY, STEP, Controller, SteadyRing, response


def settled(genes, cells, time):
    """The ring in its steady state, kept round until then."""
    ring = SteadyRing(genes, cells)
    while ring.time < time - 1e-6:
        ring.step()
        if ring.steps % 5 == 0:
            ring.make_round()
    ring.make_round()
    return ring


def one_response(job):
    genes, cells, start, kind, cause = job
    ring = SteadyRing(genes, cells)
    ring.load(start)
    return response(ring, kind, cause)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", choices=("learn", "run", "ripples"))
    parser.add_argument("rest", nargs="*", help="learn: file to write; both: gene=value, see STEADY in hamming/steady_ring.py")
    parser.add_argument("--model")
    parser.add_argument("--cells", type=int, default=48, help="across the can")
    parser.add_argument("--settle", type=float, default=40)
    parser.add_argument("--time", type=float, default=200)
    parser.add_argument("--kick", type=float, default=0.02)
    args = parser.parse_intermixed_args()
    genes = {**STEADY, **{k: float(v) for k, v in (x.split("=") for x in args.rest if "=" in x)}}
    ring = settled(genes, args.cells, args.settle)
    if args.what == "ripples":
        for surface in surfaces(round_part(ring))[2::4]:
            spin, rise = ring.wanted_spin(surface["depth"])
            print(f"depth {surface['depth']:.2f}  spin {spin:.2f}  growth {growth(surface, spin, rise):.2f}", flush=True)
        return
    if args.what == "learn":
        with tempfile.TemporaryDirectory() as folder, Pool(4) as pool:
            start = os.path.join(folder, "start.npz")
            ring.save(start)
            jobs = [(genes, args.cells, start, kind, cause) for kind in COILS for cause in COILS[kind] + PUSHES[kind]]
            np.savez([x for x in args.rest if "=" not in x][0], **dict(zip([job[-2] + "_" + job[-1] for job in jobs], pool.map(one_response, jobs, 1))))
        return
    controllers = {}
    if args.model:
        with np.load(args.model) as d:
            controllers = {kind: Controller([d[kind + "_" + c] for c in COILS[kind] + PUSHES[kind]], order=ORDER[kind]) for kind in COILS}
    for name, share in (("tilt", 1), ("shift", 0.5), ("stretch", 0.5)):
        ring.shove(name, share * args.kick)
    most = 0.0
    while ring.time < args.time - 1e-6:
        for kind, controller in controllers.items():
            for coil, change in zip(COILS[kind], controller.act(ring.probes(kind))):
                ring.push(coil, change)
            most = max(most, abs(controller.current).max())
        for _ in range(EVERY):
            ring.step()
        if ring.steps % round(5 / STEP) == 0:
            now = ring.measure()
            flux, held = ring.score(now)
            print(f"t {ring.time:4.0f}  trapped flux {flux:.2f}  held {held:.3f}  over coil field {now['net'] / now['coil']:.3f}  motion/heat {ring.motion_share():.2f}"
                  f"  control field {most:.4f}  pitch {' '.join(f'{q:.2f}' for q in ring.pitch()[1][::5])}  modes n=1-5", *[f"{m:.4f}" for m in now["modes"]], flush=True)
            most = 0.0
            if flux < 0.6 or now["modes"][0] > 0.4:
                print("lost")
                break


if __name__ == "__main__":
    main()
