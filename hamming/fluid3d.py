"""Ideal magnetohydrodynamics in closed 3D boxes: a plasma many ion orbits across behaves like this conducting fluid.

The solver is fluid3d.cpp; it is compiled with g++ on first use. About 20 million cell updates per second on 4 cores.

The walls conduct perfectly: the field that crosses them is frozen. Plasma that reaches cells with `sink` > 0 is absorbed;
cells with `sink` < 0 are solid metal, perfectly conducting unless they are given a resistivity. Density is raised where a wave would exceed the speed `fastest`.
Units: mu_0 = 1, so pressure and B^2/2 compare directly.
"""
import ctypes
import hashlib
import os
import subprocess
import tempfile
from functools import cache
from pathlib import Path

import numpy as np

SOURCE = Path(__file__).with_suffix(".cpp")
LONGEST = 256   # cells along z, limited by the buffers of the solver


@cache
def _library():
    target = Path(tempfile.gettempdir()) / f"hamming-{os.getuid()}" / f"fluid3d-{hashlib.sha256(SOURCE.read_bytes()).hexdigest()[:16]}.so"
    if not target.exists():
        target.parent.mkdir(mode=0o700, exist_ok=True)
        part = target.with_suffix(f".{os.getpid()}")
        subprocess.run(["g++", "-O3", "-fno-math-errno", "-fno-trapping-math", "-march=native", "-mprefer-vector-width=512", "-fopenmp",
                        "-shared", "-fPIC", "-o", part, SOURCE], check=True)
        part.replace(target)
    library = ctypes.CDLL(str(target))
    array = np.ctypeslib.ndpointer(np.float32, flags="C")
    library.run.argtypes = [ctypes.c_int] * 3 + [ctypes.c_float] * 7 + [ctypes.c_int] + [array] * 5 + [ctypes.POINTER(ctypes.c_float)]
    return library


def run(u, b, sink, h, duration, gamma=5 / 3, density_floor=0.05, pressure_floor=2e-3, fastest=3.0, courant=0.3, eta=None, held=None):
    """Advance one box and return the new u and b. The number of threads follows OMP_NUM_THREADS.

    u: conserved density, momentum (3) and energy, shape (5, nx, ny, nz)
    b: field through the lower face of every cell, shape (3, nx + 1, ny + 1, nz + 1)
    sink: absorption rate, negative in metal, shape (nx, ny, nz); h: cell size
    eta: resistivity of the metal cells, shape (nx, ny, nz); held: field that outside coils keep up against it, like b
    """
    if sink.shape[2] > LONGEST:
        raise ValueError(f"at most {LONGEST} cells along z")
    u, b = u.astype(np.float32, order="C"), b.astype(np.float32, order="C")
    reached = ctypes.c_float(0)
    _library().run(*sink.shape, h, gamma, density_floor, pressure_floor, fastest, courant, duration, 10 ** 7, u, b,
                   *[np.ascontiguousarray(x, np.float32) for x in (sink, 0 * sink if eta is None else eta, 0 * b if held is None else held)],
                   ctypes.byref(reached))
    if reached.value < 0.999 * duration or not np.isfinite(u).all():
        raise FloatingPointError("the time step collapsed")
    return u, b


class Box:
    """Grid of nx x nx x nz cubic cells of size h around the origin, with an absorbing layer at the walls.

    radius, height: inner size of a round metal can inside the box; None: up to the box
    """

    def __init__(self, nx, nz, h, radius=None, height=None):
        self.shape, self.h, self.width, self.height = (nx, nx, nz), h, nx * h, nz * h
        self.faces = [(np.arange(n + 1) - n / 2) * h for n in self.shape]
        self.centres = [x[:-1] + h / 2 for x in self.faces]
        self.cells = np.meshgrid(*self.centres, indexing="ij")
        self.to_wall = np.min([n * h / 2 - abs(x) for n, x in zip(self.shape, self.cells)], axis=0)
        if radius is not None:
            self.to_wall = np.minimum(self.to_wall, radius - np.hypot(*self.cells[:2]))
        if height is not None:
            self.to_wall = np.minimum(self.to_wall, height / 2 - abs(self.cells[2]))
        self.sink = np.where(self.to_wall < 1.6 * h, 5.0, 0.0)
        self.sink[self.to_wall < 0] = -50.0

    def edges(self, c):
        """Middle points of the cell edges along direction c, where component c of a vector potential belongs."""
        return np.meshgrid(*[self.centres[d] if d == c else self.faces[d] for d in range(3)], indexing="ij")

    def curl(self, a):
        """Field through the cell faces from a vector potential on the edges; free of sources by construction."""
        b = np.zeros((3, *[n + 1 for n in self.shape]))
        b[0][:, :-1, :-1] = np.diff(a[2], axis=1) - np.diff(a[1], axis=2)
        b[1][:-1, :, :-1] = np.diff(a[0], axis=2) - np.diff(a[2], axis=0)
        b[2][:-1, :-1, :] = np.diff(a[1], axis=0) - np.diff(a[0], axis=1)
        return b / self.h


def cell_field(b):
    return 0.5 * np.stack([b[0][:-1, :-1, :-1] + b[0][1:, :-1, :-1], b[1][:-1, :-1, :-1] + b[1][:-1, 1:, :-1], b[2][:-1, :-1, :-1] + b[2][:-1, :-1, 1:]])


def conserved(density, velocity, pressure, b, gamma=5 / 3):
    energy = pressure / (gamma - 1) + 0.5 * density * (velocity ** 2).sum(0) + 0.5 * (cell_field(b) ** 2).sum(0)
    return np.stack([density, *(density * velocity), energy])


def pressure(u, b, gamma=5 / 3):
    return (gamma - 1) * (u[4] - 0.5 * (u[1:4] ** 2).sum(0) / u[0] - 0.5 * (cell_field(b) ** 2).sum(0))
