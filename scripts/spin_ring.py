"""Follow one spinning plasma ring and print whether it stays calm.

  python scripts/spin_ring.py --drive 1.3 --mass 2.5                    # the longest-lived ring
  python scripts/spin_ring.py --drive 1.3 --mass 2.5 twist=0            # the same without twist
  python scripts/spin_ring.py --drive 1.3 --mass 2.5 --wall-time 300    # behind a wall with resistance
"""
import argparse

from hamming.spinning_ring import CALM, SpinningRing

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("changes", nargs="*", help="gene=value, see hamming/spinning_ring.py")
parser.add_argument("--cells", type=int, default=48, help="across the can")
parser.add_argument("--time", type=float, default=44)
parser.add_argument("--drive", type=float, default=0)
parser.add_argument("--mass", type=float, default=0)
parser.add_argument("--push", type=float, default=1)
parser.add_argument("--wall-time", type=float, help="see SpinningRing; default: a perfectly conducting wall")
args = parser.parse_args()
ring = SpinningRing({**CALM, **{k: float(v) for k, v in (x.split("=") for x in args.changes)}}, args.cells, args.push, args.wall_time)
now = ring.start
while True:
    flux, held = ring.score(now)
    print(f"t {now['time']:4.0f}  trapped flux {flux:.2f}  pressure/coil field {held:.2f}  heat {now['heat']:.2f}  motion {now['motion']:.2f}  mass {now['mass']:.2f}"
          f"  work {now['work']:.2f}  modes n=1-5", *[f"{m:.3f}" for m in now["modes"]], flush=True)
    if now["time"] >= args.time or flux < 0.3:
        break
    now = ring.advance(2, args.drive, args.mass)
print(f"{flux:.0%} of the trapped flux left at the end" if flux >= 0.3 else "lost")
