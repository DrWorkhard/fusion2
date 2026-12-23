"""Stellarator designs at reactor size: plasma edge and coils from one JSON file each in `data/designs`.

`hot8` is our own. The published ones come from the XCoil dataset (https://doi.org/10.5281/zenodo.25127497, CC BY 4.0),
which rescales the QUASR database.
"""
import json

import numpy as np

from hamming.geometry import DATA, Coils


def load_design(name, samples=64):
    """Returns the plasma edge as a function (theta, phi) -> (R, Z), the number of field periods, and all coils."""
    return build_design(read_design(name), samples)


def read_design(name):
    return json.loads((DATA / "designs" / f"{name}.json").read_text())


def save_design(name, design):
    (DATA / "designs" / f"{name}.json").write_text(json.dumps(design, separators=(",", ":")) + "\n")


def build_design(design, samples=64):
    nfp, (m, n, rc, zs) = design["nfp"], np.array(design["edge"]).T

    def boundary(theta, phi):
        angle = np.multiply.outer(theta, m) - nfp * np.multiply.outer(phi, n)
        return np.cos(angle) @ rc, np.sin(angle) @ zs

    series = np.array(design["coils"])  # (coil, xyz, [a0, b1, a1, b2, a2, ...]) with b for sin and a for cos
    k = np.arange(1, series.shape[2] // 2 + 1)[:, None]
    u = 2 * np.pi * np.arange(samples) / samples
    b, a = series[:, :, 1::2], series[:, :, 2::2]
    points = np.swapaxes(series[:, :, :1] + b @ np.sin(k * u) + a @ np.cos(k * u), 1, 2)
    tangents = np.swapaxes(2 * np.pi * (b @ (k * np.cos(k * u)) - a @ (k * np.sin(k * u))), 1, 2)
    currents = np.array(design["currents"])

    # Each base coil appears once per field period, and once more mirrored with opposite current.
    copies = []
    for angle in 2 * np.pi * np.arange(nfp) / nfp:
        rotation = np.array([[np.cos(angle), -np.sin(angle), 0], [np.sin(angle), np.cos(angle), 0], [0, 0, 1]])
        for sign, move in ((1, rotation), (-1, rotation @ np.diag([1, -1, -1]))):
            copies.append((points @ move.T, tangents @ move.T, sign * currents))
    return boundary, nfp, Coils(*(np.concatenate(part) for part in zip(*copies)))
