"""Plasma rings without a coil or post in the middle: equilibria from the field-reversed configuration to the spheromak.

Axisymmetric force balance (Grad-Shafranov) between a coil field and a plasma whose edge has radius 1 in the midplane.
s runs from 0 at the edge to 1 at the pressure maximum.
"""
from dataclasses import dataclass

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as sla
from scipy.interpolate import RectBivariateSpline, RegularGridInterpolator

S = np.linspace(0, 1, 201)
OUTER = 2.0   # radius up to which the equilibrium is computed


@dataclass
class Ring:
    flux: RectBivariateSpline   # poloidal flux (r, z), negative inside the plasma
    depth: float                # flux between edge and pressure maximum
    pressure: np.ndarray        # on S
    toroidal: np.ndarray        # r times toroidal field, on S
    height: float               # of the vessel

    def psi(self, r, z):
        z = np.clip(z, -self.height / 2, self.height / 2)
        rim = np.minimum(r, OUTER)
        return self.flux.ev(rim, z) + 0.5 * (r ** 2 - rim ** 2) / OUTER * self.flux.ev(rim, z, dx=1)

    def s(self, r, z):
        return np.clip(-self.psi(r, z) / self.depth, 0, 1) * (r < 1.6)


def _cumulative(g):
    return np.concatenate([[0], np.cumsum(0.5 * (g[1:] + g[:-1]))]) * S[1]


def solve_ring(twist, height, mirror=0.0, pressure_shape=(1.0, 0.0), field_shape=(1.0, 0.0), length=1.0, n=81, iterations=400):
    """Find the equilibrium, or return None.

    twist: 0 pressure alone carries the current (field-reversed plasma), 1 no pressure at all (spheromak)
    mirror: weakens (positive: in the middle) the coil field; shapes: s^a (1 - b s^2) for the two current drives
    length: of the first guess
    """
    k = int(round(height / 2 / OUTER * (n - 1))) + 1
    r, z = np.linspace(0, OUTER, n), np.linspace(0, height / 2, k)
    hr, hz = r[1], z[1]
    rr, zz = np.meshgrid(r, z, indexing="ij")
    ri = np.maximum(r, 1e-9)
    dr = sp.diags([1 / hr ** 2 + 1 / (2 * ri[1:] * hr), np.full(n, -2 / hr ** 2), 1 / hr ** 2 - 1 / (2 * ri[:-1] * hr)], [-1, 0, 1])
    dz = sp.diags([1 / hz ** 2, -2 / hz ** 2, 1 / hz ** 2], [-1, 0, 1], (k, k)).tolil()
    dz[0, 1] = 2 / hz ** 2   # mirror symmetric about the midplane
    matrix = (sp.kron(dr, sp.identity(k)) + sp.kron(sp.identity(n), dz)).tolil()
    edge = np.zeros((n, k), bool)
    edge[0] = edge[-1] = edge[:, -1] = True
    for q in np.flatnonzero(edge):
        matrix.rows[q], matrix.data[q] = [q], [1.0]
    solver = sla.splu(matrix.tocsc())

    def solve(rhs):
        return solver.solve(rhs.ravel()).reshape(n, k)

    fixed = np.zeros((n, k))
    fixed[-1] = 0.5 * OUTER ** 2 * (1 - mirror * np.cos(2 * np.pi * z / height))
    fixed[:, -1] = 0.5 * r ** 2 * (1 + mirror)
    fixed[0] = 0
    vacuum = solve(fixed)
    drive = [S ** a * (1 - b * S ** 2) for a, b in (pressure_shape, field_shape)]
    drive = [g / abs(g).max() for g in drive]
    psi = vacuum - 0.6 * np.exp(-((rr - 0.7) / 0.35) ** 2 - (zz / length) ** 2) * rr ** 2
    current = None
    for _ in range(iterations):
        depth = max(-psi.min(), 1e-4)
        s = np.clip(-psi / depth, 0, 1)
        new = (1 - twist) * rr / 0.7 * np.interp(s, S, drive[0]) + twist * 0.7 / np.maximum(rr, 0.02) * np.interp(s, S, drive[1])
        new = np.where((psi < 0) & (rr < 1.6) & ~edge, new, 0)
        current = new if current is None else 0.6 * current + 0.4 * new
        plasma = solve(rr * current)
        at_edge = np.interp(1.0, r, plasma[:, 0])
        if at_edge == 0:   # the plasma has vanished
            return None
        scale = -np.interp(1.0, r, vacuum[:, 0]) / at_edge
        target = vacuum + scale * plasma
        error = abs(target - psi).max()
        if not np.isfinite(error):
            return None
        psi = 0.5 * (psi + target)
        if error < 1e-8:
            break
    depth = -psi.min()
    if error > 1e-3 or depth < 0.03 or scale < 0:
        return None
    full = np.concatenate([psi[:, :0:-1], psi], 1)
    squared = 2 * scale * twist * 0.7 * depth * _cumulative(drive[1])
    return Ring(RectBivariateSpline(r, np.concatenate([-z[:0:-1], z]), full), depth,
                scale * (1 - twist) / 0.7 * depth * _cumulative(drive[0]), np.sqrt(np.maximum(squared, 0)), height)


def ring_potential(ring, box):
    """Vector potential of the equilibrium field on the edges of a fluid3d.Box."""
    r, z = np.linspace(0, 1.7, 341), box.faces[2]
    rr, zz = np.meshgrid(r, z, indexing="ij")
    s = ring.s(rr, zz)
    g = np.where(s > 0, np.interp(s, S, ring.toroidal), 0) / np.maximum(rr, 1e-3)
    axial = (np.cumsum(g[::-1], 0)[::-1] - 0.5 * g) * r[1]
    axial = RegularGridInterpolator((r, z), axial, bounds_error=False, fill_value=0)
    a = []
    for c in range(3):
        x, y, zc = box.edges(c)
        radius = np.maximum(np.hypot(x, y), 1e-6)
        if c == 2:
            a.append(axial((radius, zc)))
        else:
            a.append(ring.psi(radius, zc) / radius ** 2 * (-y if c == 0 else x))
    return a
