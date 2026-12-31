"""Improve a spinning ring step by step while it stays calm.

Each round finds every deformation that grows, or nearly does, whatever its speed. Left and right vectors tell how each number of the ring changes
that growth, so that one round costs little more than one check. Ripples and pressure are varied number by number. A linear program then picks the change
of all numbers at once, four step lengths are tried, and the best one is kept if the full check confirms it.

A ring that has settled in 3D is a little uneven and less calm than the drawn one. `settled` puts that in, so that the search sees it.

A calm layer does not show how close it is to rippling. Each is therefore also checked with a pressure fall STEEPER times as steep.
"""
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.optimize import linprog

from hamming.ring_design import balance, edge_share, held, round_part, spin_of
from hamming.ring_growth import GASES, matrix, mirror, modes, places
from hamming.ripples import LAYERS, surfaces
from hamming.ripples import growth as ripple_growth

SPREAD = dict(pressure=[0.030, 0.024, 0.023, 0.022, 0.027, 0.030, 0.032, 0.032], toroidal=[0.005, 0.012, 0.023, 0.034, 0.047, 0.063, 0.079],
              spin=[0.06, 0.06, 0.06, 0.08, 0.15], middle=0.15, field=0.06, height=0.05, flux=0.008, density=[0.1, 0.1, 0.1, 0.1, 0.15])      # typical changes
CHECKED = (0, 1, 2, 3, 4, 5, 7, 9, 12, 15, 18, 22, 28, 36, 40, 44)      # of the LAYERS, close together at the edge
STEEPER = 1.4
RESERVE = 0.05                              # growth allowed when steeper
PITCH = 0.45, 0.95                          # with a layer where every line closes after one turn the core tilts with it; the pitch still falls by 0.03 further in
WAVES = 1, 2, 3, 4, 5, 6, 8                  # around the axis; a ring calm for 1 to 3 waves and for the finest ripples may still grow at 0.3 with 5
DEPTHS = np.array([0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.96])        # where the pitch is checked
MOTION = 0.2                                # over the heat; more has a price
PUSH = 8.0                                  # that price
EDGE_SPIN, EDGE_DENSITY = -0.15, 0.55         # the edge rubs on the exhaust and loses plasma to it; this is what the 3D simulation settles to
CELLS = 80                                  # across the ring; with 64 the triangles of the core that grow in 3D hardly show
COLD = 0.2                                  # pressure at the edge, over the highest, that is low enough for now
EDGE = 12.0                                 # price of more
RIPPLES = 4.0                               # price of growth of the finest ripples, for each layer
UNREST = 12.0                               # price of growth of a large deformation beyond SLOW; the reserve is needed, since 0.00 here still grew at 0.02 to 0.04 on fine 3D grids
SLOW = -0.02
STILL = (0.06, 0.09), (0.26, 0.045)         # crests at the edge that move past the wall more slowly than the first may grow at up to the second; in 3D they stop at 2 % or do not show
PROBE = 0.1                                 # of SPREAD, to find slopes
UNEVEN = dict(np.load(Path(__file__).parents[1] / "data" / "settled_ring.npz"))       # a settled 3D run on 96 cells less the ring it was drawn from; r, z over half the height. In the core 1 % of the pressure decides: check a new ring with its own settled profiles


def settled(ring, cells, rows=None):
    """The ring with the unevenness it gets in 3D."""
    table = balance(ring, cells, rows)
    if table is not None:
        at = tuple(np.meshgrid(table["r"], table["z"] / table["top"], indexing="ij"))
        for key in ("density", "pressure", "speed", "radial", "toroidal", "axial"):
            table[key] = table[key] + RegularGridInterpolator((UNEVEN["r"], UNEVEN["z"]), UNEVEN[key], bounds_error=False, fill_value=0)(at)
    return table


def unpack(numbers):
    ring, at = {}, 0
    for key, value in SPREAD.items():
        n = np.size(value)
        ring[key] = [float(x) for x in numbers[at:at + n]] if np.ndim(value) else float(numbers[at])
        at += n
    ring["pressure"] = np.maximum.accumulate(np.maximum(ring["pressure"], 0.02)).tolist()        # heat flows outwards, no hollow can last
    ring["toroidal"] = np.maximum.accumulate(np.maximum(ring["toroidal"], 1e-3)).tolist()
    ring["height"] = float(np.clip(ring["height"], 0.7, 1.2))
    ring["density"] = np.maximum.accumulate(np.clip(ring["density"], 0.06, 4)).tolist()            # nor a dense mantle around a thin core
    ring["spin"][0] = max(ring["spin"][0], EDGE_SPIN)
    ring["density"][0] = EDGE_DENSITY * ring["density"][1]
    return ring


def pack(ring):
    return np.concatenate([np.atleast_1d(ring[key]) for key in SPREAD])


def ripples(ring, table, steeper=1.0):
    """Growth of the finest ripples in the CHECKED layers, between -0.3 and 1."""
    layers, found = surfaces(round_part(table)), []
    for layer in (layers[i] for i in CHECKED):
        spin, slope = float(spin_of(ring, layer["depth"])), float(spin_of(ring, layer["depth"] + 0.05) - spin_of(ring, layer["depth"] - 0.05)) / 0.1
        found.append(ripple_growth({**layer, "heat_slope": steeper * layer["heat_slope"]}, spin, slope))
    return np.clip(found, -0.3, 1)


def overview(ring, table):
    """Held pressure, motion, edge pressure, by how much the pitch leaves its range at DEPTHS, and ripples in excess."""
    turns = np.array([layer["pitch"] for layer in surfaces(round_part(table))])
    turns = np.interp(DEPTHS, LAYERS, np.convolve(np.pad(turns, 2, mode="edge"), np.ones(5) / 5, "valid"))
    return np.concatenate([held(table), [edge_share(ring)], PITCH[0] - turns, turns - PITCH[1], ripples(ring, table), ripples(ring, table, STEEPER) - RESERVE])


def _overview(numbers):
    ring = unpack(numbers)
    table = balance(ring, 56)
    try:
        return None if table is None else overview(ring, table)
    except (IndexError, ValueError):       # no closed surfaces near the edge
        return None


def score(seen, growths):
    """Held pressure less a price for a hot edge, for motion and for whatever is not calm."""
    pressure, motion, edge, excess = seen[0], seen[1], seen[2], seen[3:]
    pitch, rippling = excess[:2 * len(DEPTHS)], excess[2 * len(DEPTHS):]
    return (0.6 * pressure - EDGE * max(0, edge - COLD) - PUSH * max(0, motion - MOTION) - 0.5 * np.maximum(pitch, 0).sum() - RIPPLES * np.maximum(rippling - 0.02, 0).sum()
            - UNREST * np.maximum(np.asarray(growths) - SLOW, 0).sum())


def counts(n, growth):
    return growth.real > next((limit for speed, limit in STILL if abs(growth.imag) / n < speed), -9)


def _find(task):
    numbers, n, near, gas, *floor = task
    return [(n, gas, *found) for found in modes(settled(unpack(numbers), CELLS), n, near, gas, floor=floor[0] if floor else -0.15) if counts(n, found[0])]


def deformations(pool, ring, waves=WAVES):
    """Every one that grows or nearly does, fastest first: waves around the axis, gas, growth + i turning, state."""
    table, numbers, kept = settled(ring, CELLS), pack(ring), []
    for found in pool.imap(_find, [(numbers, n, near, gas) for n in waves for near in places(table, n) for gas in (GASES if n == 1 else ["", " thin"])]):
        for new in found:
            if not any(new[:2] == old[:2] and abs(new[2] - old[2]) < 0.004 for old in kept):
                kept.append(new)
    return sorted(kept, key=lambda d: -d[2].real)[:40]        # calm ones too: a small change can wake them


def with_sleeping(pool, numbers, found, woken):
    """Adds deformations that die out fast here, but grew after an earlier try: near the turning at which that try woke them."""
    for new in pool.imap(_find, [(numbers, n, 0.05 + 1j * turning, gas, -0.8) for n, gas, turning in woken]):
        close = [d for d in new if not any(d[:2] == e[:2] and abs(d[2] - e[2]) < 0.004 for e in found)]
        found = found + sorted(close, key=lambda d: -d[2].real)[:3]
    return found


def distinct(found):
    """Without those that turn about as fast as a faster growing one with as many crests; these are looked for together."""
    return [d for i, d in enumerate(found) if not any(d[:2] == e[:2] and abs(d[2].imag - e[2].imag) < 0.35 for e in found[:i])]


def _mirror(task):
    numbers, n, gas, value, state = task
    return mirror(settled(unpack(numbers), CELLS), n, gas, value, state)


def _slopes(task):
    """The overview and the growths, to first order, for changed numbers."""
    numbers, found, rows = task
    seen, table = _overview(numbers), settled(unpack(numbers), CELLS, rows)
    if seen is None or table is None:
        return None
    changed = {key: matrix(table, key[0], *GASES[key[1]]) for key in {d[:2] for d, _ in found}}
    return np.concatenate([seen, [np.vdot(left, changed[n, gas] @ state).real for (n, gas, _, state), left in found]])


def _again(task):
    numbers, n, gas, turning = task
    table = settled(unpack(numbers), CELLS)
    return 9.0 if table is None else max((w.real for w, _ in modes(table, n, 0.12 + 1j * turning, gas, count=4) if counts(n, w)), default=-0.06)


def improve(pool, ring, rounds, step=0.4, verbose=False):
    """Yields (ring, score, overview, deformations) after each round."""
    numbers, spread = pack(unpack(pack(ring))), pack(SPREAD)
    seen, found = _overview(numbers), deformations(pool, unpack(numbers))
    best, slopes, size = score(seen, [d[2].real for d in distinct(found)]), None, len(numbers)
    woken = []
    yield unpack(numbers), best, seen, found
    for _ in range(rounds):
        if slopes is None:
            pairs = list(zip(found, pool.map(_mirror, [(numbers, *d) for d in found], 1)))
            rows = len(settled(unpack(numbers), CELLS)["z"])        # the same grid for all, so that their matrices compare
            probed = pool.map(_slopes, [(x, pairs, rows) for x in (numbers, *(numbers + PROBE * spread * np.identity(size)))], 1)
            free = np.array([p is not None for p in probed[1:]])
            slopes = np.array([(p - probed[0]) / PROBE if p is not None else 0 * probed[0] for p in probed[1:]]).T
        # change every number by x; the excess of each limit may be bought at the price that `score` has for it
        limits = np.concatenate([seen[3:], [d[2].real for d in found]])
        count, pitches = len(limits), 2 * len(DEPTHS)
        price = np.concatenate([np.full(pitches, 0.5), np.full(count - pitches - len(found), RIPPLES), np.full(len(found), UNREST)])
        gain = -0.6 * slopes[0] + (EDGE * slopes[2] if seen[2] > COLD - 0.003 else 0) + (PUSH * slopes[1] if seen[1] > MOTION - 0.01 else 0)
        tries = []
        for reach in step * np.array([0.35, 0.7, 1.4, 2.5]):
            answer = linprog(np.concatenate([gain, price]), A_ub=np.hstack([slopes[3:], -np.identity(count)]), b_ub=-0.01 - limits - np.where(np.arange(count) < count - len(found), 0, -SLOW),
                             bounds=[(-reach, reach) if ok else (0, 0) for ok in free] + [(0, None)] * count)
            tries.append(pack(unpack(numbers + spread * answer.x[:size])))
        looks = pool.map(_overview, tries, 1)
        tracked = distinct(found)
        growths = np.reshape(pool.map(_again, [(x, n, gas, w.imag) for x in tries for n, gas, w, _ in tracked], 1), (len(tries), -1))
        scores = [-9 if look is None else score(look, g) for look, g in zip(looks, growths)]
        if verbose:
            for x, look, g, points in zip(tries, looks, growths, scores):
                print(f"  try {points:.3f} " + ("nothing" if look is None else f"held {look[0]:.3f} motion {look[1]:.3f} edge {look[2]:.2f} pitch out {np.maximum(look[3:3 + 2 * len(DEPTHS)], 0).sum():.2f} "
                      f"ripples {np.maximum(look[3 + 2 * len(DEPTHS):] - 0.02, 0).sum():.2f}") + " grows " + " ".join(f"{d[0]}{d[1][:2]} {v:.3f}" for d, v in zip(tracked, g)), flush=True)
        i = int(np.argmax(scores))
        better = False
        if scores[i] > best + 1e-3:
            again = deformations(pool, unpack(tries[i]))
            full = score(looks[i], [d[2].real for d in distinct(again)])
            better = full > best + 1e-3
            if verbose:
                print(f"  full check {full:.3f}  " + "  ".join(f"{n}{gas[:2]} {w.real:.3f}/{w.imag:.2f}" for n, gas, w, _ in distinct(again)[:9]), flush=True)
        if better:
            numbers, seen, found, best, slopes, step = tries[i], looks[i], with_sleeping(pool, tries[i], again, woken), full, None, min(step * (0.6, 1, 1.5, 2)[i], 1.5)
        else:
            new = [d[:2] + (d[2].imag,) for d in distinct(again) if d[2].real > 0] if scores[i] > best + 1e-3 else []
            new = [w for w in new if not any(w[:2] == d[:2] and abs(w[2] - d[2].imag) < 0.15 for d in distinct(found))]
            if new:
                woken, found, slopes = woken + new, with_sleeping(pool, numbers, found, new), None
            step *= 0.6 if new else 0.3
        yield unpack(numbers), best, seen, found
        if step < 0.015:
            return
