"""Breed plasma rings without coils in the middle that keep a high pressure.

Every candidate gets a push and must survive in ideal 3D magnetohydrodynamics; the best survivors are crossed and mutated.
The result file is updated all the time and a new run continues it.

  python scripts/breed_plasma.py out.json --minutes 60 --drive 1.3 --mass 2.5
"""
import argparse
import json
import os
import time
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

from hamming.spinning_ring import CALM, RANGES, SpinningRing  # noqa: E402

LOW, HIGH = np.array(list(RANGES.values())).T


def trial(genes, cells, end, drive, mass, threshold):
    """Score at the end: trapped flux left times held pressure. Hopeless candidates stop early."""
    history = []
    try:
        ring = SpinningRing(dict(zip(RANGES, genes)), cells)
        if ring.score(ring.start)[1] < 0.05 or ring.start["trapped"] > -1e-3:
            return genes, 0.0, history
        for k in range(4):
            history.append(ring.score(ring.advance(end / 4, drive, mass)))
            score = history[-1][0] * history[-1][1]
            if score < threshold:
                return genes, score * ((k + 1) / 4) ** 2 / 2, history
    except (ValueError, FloatingPointError):
        return genes, 0.0, history
    return genes, score, history


def child(rng, results):
    best = sorted([x for x in results if x[1] > 0], key=lambda x: -x[1])[:40]
    if len(best) < 12 or rng.random() < 0.12:
        return list(rng.uniform(LOW, HIGH))
    a, b, c = [np.array(best[int(len(best) * rng.random() ** 2)][0]) for _ in range(3)]
    change = 0.6 * (b - c) + 0.05 * (HIGH - LOW) * rng.normal(size=len(LOW))
    return list(np.clip(np.where(rng.random(len(LOW)) < 0.45, a + change, a), LOW, HIGH))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out", type=Path)
    parser.add_argument("--minutes", type=float, default=60)
    parser.add_argument("--cells", type=int, default=48)
    parser.add_argument("--time", type=float, default=12)
    parser.add_argument("--drive", type=float, default=0)
    parser.add_argument("--mass", type=float, default=0)
    args = parser.parse_args()
    results = json.loads(args.out.read_text()) if args.out.exists() else []
    rng, end = np.random.default_rng(len(results)), time.time() + 60 * args.minutes
    seeds = [] if results else [[CALM[k] for k in RANGES]]

    def save():
        part = args.out.with_suffix(".part")
        part.write_text(json.dumps(results))
        part.replace(args.out)

    with Pool() as pool:
        def submit():
            scores = sorted([x[1] for x in results], reverse=True)
            threshold = 0.7 * scores[40] if len(scores) > 40 else 0.02
            genes = seeds.pop() if seeds else child(rng, results)
            return pool.apply_async(trial, (genes, args.cells, args.time, args.drive, args.mass, threshold))

        jobs = [submit() for _ in range(pool._processes)]
        while jobs:
            time.sleep(0.05)
            for job in [j for j in jobs if j.ready()]:
                jobs.remove(job)
                results.append(job.get())
                save()
                if time.time() < end:
                    jobs.append(submit())
    print(len(results), "tested")
    for genes, score, history in sorted(results, key=lambda x: -x[1])[:8]:
        print(f"{score:.3f}", *[f"{k} {v:.2f}" for k, v in zip(RANGES, genes)], "| flux, pressure:", *[f"{a:.2f}/{b:.2f}" for a, b in history])


if __name__ == "__main__":
    main()
