"""Breed plasma rings that keep a high pressure without coils in the middle.

Every candidate is an equilibrium plus rotation, flow and extra coils. It gets a firm push and must survive in ideal 3D
magnetohydrodynamics. The best survivors are crossed and mutated. Runs until --hours are over and can be continued.

  python scripts/breed_plasma.py out.json --hours 8 [--start old.json]
"""
import argparse
import json
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from hamming.fluid3d import Box, cell_field, conserved, pressure, run
from hamming.ring_plasma import S, ring_potential, solve_ring

FLOOR = 2e-3
HEIGHTS = (24, 32, 40, 56, 72, 96)   # cells; the width is always --cells
RANGES = {
    "twist": (0, 1), "p_edge": (0, 4), "p_hollow": (0, 1.4), "f_edge": (0, 4), "f_hollow": (-1, 1.6), "height": (0.5, 2.4),
    "mirror": (-0.3, 0.9), "length": (0.3, 2), "wall": (1.15, 1.6), "rotation": (-1.5, 1.5), "shear": (-2, 2), "along": (-1, 1),
    "coil2": (-0.5, 0.5), "coil3": (-0.5, 0.5), "helix": (-0.5, 0.5), "density": (0, 1)}
OPTIONAL = ("rotation", "shear", "along", "coil2", "coil3", "helix")
NAMES = list(RANGES)
LOW, HIGH = np.array(list(RANGES.values())).T
STAGES = (6.0, 15.0, 40.0)   # Alfven times of a unit length in the mean field


def build(genes, cells):
    """Return box, u, b of a candidate, or None if it has no equilibrium. genes: values in the order of NAMES."""
    g = dict(zip(NAMES, map(float, genes)))
    h = 2 * g["wall"] / cells
    nz = min(HEIGHTS, key=lambda n: abs(np.log(n / (cells * g["height"]))))
    ring = solve_ring(g["twist"], nz * h, g["mirror"], (g["p_edge"], g["p_hollow"]), (g["f_edge"], g["f_hollow"]), g["length"])
    if ring is None:
        return None
    box = Box(cells, nz, h)
    x, y, z = box.cells
    r = np.hypot(x, y)
    a = ring_potential(ring, box)
    ex, ey, ez = box.edges(2)
    er, phi, w = np.hypot(ex, ey), np.arctan2(ey, ex), g["wall"]
    a[2] = a[2] + g["coil2"] * er ** 2 / 2 / w * np.cos(2 * phi) + g["coil3"] * er ** 3 / 3 / w ** 2 * np.cos(3 * phi)
    a[2] = a[2] + g["helix"] * er ** 2 / 2 / w * np.cos(2 * phi - 2 * np.pi / box.height * ez)
    b = box.curl(a)
    field = cell_field(b)
    s = ring.s(r, z)
    p = np.interp(s, S, ring.pressure)
    sound = np.sqrt(5 / 3 * max(p.max(), 0.02 * (field ** 2).sum(0).max()))
    inside = np.minimum(s / 0.1, 1)
    omega = sound * (g["rotation"] + g["shear"] * (s - 0.5)) * inside
    v = np.stack([-y * omega, x * omega, 0 * x]) + g["along"] * sound * inside * field / np.sqrt((field ** 2).sum(0).max())
    push = 0.1 * sound * np.exp(-2 * (r ** 2 + z ** 2))   # turns the ring over, plus noise
    v += push * np.stack([np.sin(2 * z), 0.5 * np.cos(2 * z), -x]) + 0.03 * sound * np.random.default_rng(0).normal(size=v.shape) * (s > 0)
    density = np.maximum(p / max(p.max(), 1e-9), 0.1) ** g["density"]
    scale = 1 / np.sqrt((field ** 2).sum(0).mean())
    return box, conserved(density, v * scale * (box.sink == 0), p * scale ** 2 + FLOOR, b * scale), b * scale


def measure(u, b, box):
    """Mean pressure (weighted with itself), pressure energy, strongest field pressure near the wall, mean field pressure in the plasma."""
    p = np.maximum(pressure(u, b) - FLOOR, 0) * (box.to_wall > 0.12)
    b2 = (cell_field(b) ** 2).sum(0) / 2
    total = max(p.sum(), 1e-9)
    return float((p ** 2).sum() / total), float(p.sum() * box.h ** 3), float(b2[box.to_wall < 0.25].max()), float((p * b2).sum() / total)


def score(now, start):
    """Pressure against the larger of coil field at the start, coil field now and field inside the plasma."""
    return now[0] / max(now[2], start[2], now[3])


def test_batch(batch, threshold):
    """Run built candidates of one shape side by side. Returns score and history of each."""
    boxes, us, bs = zip(*batch)
    u, b = np.stack(us), np.stack(bs)
    start = [measure(*x) for x in zip(u, b, boxes)]
    history, t = [[(0.0, *m)] for m in start], 0.0
    for stage, end in enumerate(STAGES):
        u, b = run(u, b, np.stack([x.sink for x in boxes]), [x.h for x in boxes], end - t, pressure_floor=FLOOR)
        t = end
        now = [measure(*x) for x in zip(u, b, boxes)]
        points = [score(m, s) for m, s in zip(now, start)]
        for h, m in zip(history, now):
            h.append((t, *m))
        if stage < len(STAGES) - 1 and max(points) < threshold * (1.6, 1.2)[stage]:
            return [p * (t / STAGES[-1]) ** 2 for p in points], history
    return points, history


def offspring(rng, population, seeds):
    if seeds:
        return np.array(seeds.pop(0))
    if len(population) < 40 or rng.random() < 0.1:
        genes = rng.uniform(LOW, HIGH)
        for name in OPTIONAL:
            if rng.random() < 0.5:
                genes[NAMES.index(name)] = 0
        return genes
    a, b, c = [np.array(population[int(len(population) * rng.random() ** 2)][0]) for _ in range(3)]
    change = 0.6 * (b - c) + 0.05 * (HIGH - LOW) * rng.normal(size=len(LOW))
    return np.clip(np.where(rng.random(len(LOW)) < 0.4, a + change, a), LOW, HIGH)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out", type=Path)
    parser.add_argument("--hours", type=float, default=1)
    parser.add_argument("--start", type=Path, nargs="*", default=[])
    parser.add_argument("--cells", type=int, default=40)
    parser.add_argument("--batch", type=int, default=4)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    rng, begin, population, waiting = np.random.default_rng(args.seed), time.time(), [], {}
    seeds = [x[0] for f in args.start for x in json.loads(f.read_text())["population"]]
    tested = reported = failed = 0
    with Pool(4) as pool:
        jobs = []
        while time.time() - begin < args.hours * 3600:
            while len(jobs) < 2 * args.batch:
                genes = offspring(rng, population, seeds)
                jobs.append((genes, pool.apply_async(build, (genes, args.cells))))
            done, jobs = [j for j in jobs if j[1].ready()], [j for j in jobs if not j[1].ready()]
            for genes, job in done:
                built = job.get()
                if built is None:
                    failed += 1
                else:
                    waiting.setdefault(built[0].shape, []).append((genes, built))
            shape = max(waiting, key=lambda k: len(waiting[k]), default=None)
            if shape is None or len(waiting[shape]) < args.batch:
                time.sleep(0.02)
                continue
            batch, waiting[shape] = waiting[shape][:args.batch], waiting[shape][args.batch:]
            threshold = population[len(population) // 2][1] if len(population) >= 40 else 0
            try:
                points, history = test_batch([x[1] for x in batch], threshold)
            except FloatingPointError:
                failed += len(batch)
                continue
            tested += len(batch)
            population += [(list(map(float, x[0])), float(p), h) for x, p, h in zip(batch, points, history) if np.isfinite(p)]
            population = sorted(population, key=lambda x: -x[1])[:80]
            if tested - reported >= 40:
                reported = tested
                args.out.write_text(json.dumps({"names": NAMES, "tested": tested, "population": population}))
                print(f"{(time.time() - begin) / 60:.0f} min, {tested} tested, {failed} without equilibrium, best",
                      [round(x[1], 3) for x in population[:4]], "median %.3f" % population[len(population) // 2][1], flush=True)
    args.out.write_text(json.dumps({"names": NAMES, "tested": tested, "population": population}))


if __name__ == "__main__":
    main()
