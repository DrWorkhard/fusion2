"""Spinning rings drawn on (r, z) in a tenth of a second: force balance with free profiles of pressure, toroidal field and spin.

A ring is a dictionary, see RING. Profiles are given over the depth s, 0 at the edge of the closed surfaces and 1 at their centre.
Lengths are in plasma radii, the can has the radius WALL. Electrons carry heat along the field at once, so that every surface has one temperature T(s).
The spin then presses the plasma outwards on it: pressure and density grow like exp(spin(s)^2 (r^2 - MIDDLE^2) / 2 T(s)).
"""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as sla
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d

WALL = 1.08
DEPTHS = np.array([0, 0.1, 0.25, 0.4, 0.55, 0.7, 0.85, 1])          # where pressure and toroidal field are given
SPIN_DEPTHS = np.array([0, 0.2, 0.47, 0.73, 1])
DENSITY_DEPTHS = np.array([0, 0.12, 0.3, 0.55, 1])
HEIGHT = 0.7123                                                      # half the height of the can for height = 1
FIELD = np.array([0.069, 0.086, 0.130, 0.187, 0.247])                # flux on the wall from the middle to the lid, for field = 1
LID = np.array([0, 0.007, 0.027, 0.062, 0.110, 0.171, 0.247])        # and on the lid from the axis to the wall
S = np.linspace(0, 1, 41)
SMOOTH = 3         # steps of S over which profiles are averaged; the 3D simulation does not keep finer structure
DENSITY = 0.79
MIDDLE = 0.7       # radius for which the profiles of pressure and density are given
FLOOR = 2e-3       # pressure of the empty space
HALO = 0.02        # flux over which the plasma on open lines thins out


class Can:
    """Solves r d/dr (1/r d flux/dr) + d2 flux/dz2 = source on cell centres, with given flux on the wall."""

    def __init__(self, cells, top, side, lid, rows=None):
        h = WALL / cells
        nz = rows or int(round(2 * top / h))
        self.h, self.hz, self.top = h, 2 * top / nz, top
        hz = self.hz
        self.r, self.z = (np.arange(cells) + 0.5) * h, (np.arange(nz) - nz / 2 + 0.5) * hz
        self.side, self.lid = side(self.z), lid(self.r)
        self.R = np.repeat(self.r[:, None], nz, 1)
        self.volume = 2 * np.pi * self.R * h * hz
        edges = np.arange(cells + 1) * h
        inner, outer = self.r / np.maximum(edges[:-1], 1e-9) / h ** 2, self.r / edges[1:] / h ** 2
        inner[0] = 0
        across = -(inner + outer)
        across[0] = -outer[0] - 2 / self.r[0] / h       # on the axis the flux grows as r^2
        across[-1] -= outer[-1]
        along = np.full(nz, -2.0)
        along[[0, -1]] -= 1
        matrix = (sp.kron(sp.diags([inner[1:], across, outer[:-1]], [-1, 0, 1]), sp.identity(nz))
                  + sp.kron(sp.identity(cells), sp.diags([np.ones(nz - 1), along, np.ones(nz - 1)], [-1, 0, 1]) / hz ** 2))
        self.solver = sla.splu(matrix.tocsc())
        source = np.zeros((cells, nz))
        source[-1] -= 2 * outer[-1] * self.side
        source[:, 0] -= 2 / hz ** 2 * self.lid
        source[:, -1] -= 2 / hz ** 2 * self.lid
        self.vacuum = self.solve(source)

    def solve(self, source):
        return self.solver.solve(source.ravel()).reshape(source.shape)

    def field(self, flux):
        """Radial and axial field."""
        over_r = np.concatenate([flux[:1], flux, 2 * self.side[None] - flux[-1:]])
        over_z = np.concatenate([2 * self.lid[:, None] - flux[:, :1], flux, 2 * self.lid[:, None] - flux[:, -1:]], 1)
        return -(over_z[:, 2:] - over_z[:, :-2]) / 2 / self.hz / self.R, (over_r[2:] - over_r[:-2]) / 2 / self.h / self.R


def can_of(ring, cells, rows=None):
    """middle: flux added at half height of the wall; field: strength of the coil field; height: of the can; all near 0 or 1."""
    top = HEIGHT * ring["height"]
    side, lid = PchipInterpolator(np.linspace(0, 1, 5), FIELD), PchipInterpolator(np.linspace(0, WALL, 7), LID)
    return Can(cells, top, lambda z: ring["field"] * side(abs(z) / top) + 0.1 * ring["middle"] * np.cos(np.pi * z / 2 / top),
               lambda r: ring["field"] * lid(r), rows)


def spin_of(ring, depth):
    return np.interp(depth, SPIN_DEPTHS, ring["spin"])


def pressure_of(ring):
    """At the depths S."""
    return gaussian_filter1d(PchipInterpolator(DEPTHS, ring["pressure"])(S), SMOOTH, mode="nearest")


def edge_share(ring):
    """Pressure where the closed surfaces end, over the highest."""
    pressure = pressure_of(ring)
    return pressure[0] / pressure.max()


def balance(ring, cells=48, rows=None, iterations=100):
    """The ring as tables on (r, z), or None. The common size of pressure and toroidal field comes out so that the ring traps ring["flux"].

    rows: of cells along the axis, square ones if not given. Giving the outer radius instead has two solutions, and which one is found depends on the grid.
    """
    can = can_of(ring, cells, rows)
    R = can.R
    pressure = pressure_of(ring)
    squared = PchipInterpolator(DEPTHS, [0, *ring["toroidal"]])(S)       # (r times toroidal field)^2
    edge = S < DEPTHS[1]
    squared[edge] = np.interp(DEPTHS[1], S, squared) * (S[edge] / DEPTHS[1]) ** 2
    root = np.sqrt(squared)
    turning = np.cumsum([0, *gaussian_filter1d(np.diff(root), SMOOTH, mode="nearest")])       # r times toroidal field; its square would not be straight at the edge
    rise = np.clip(S / 0.06, 0, 1)
    rise = rise * rise * (3 - 2 * rise)
    spin = spin_of(ring, S) * rise
    density = DENSITY * gaussian_filter1d(PchipInterpolator(DENSITY_DEPTHS, ring["density"])(S), 2, mode="nearest")
    push = density * spin ** 2 / 2
    slope = {k: np.gradient(f, S) for k, f in dict(pressure=pressure, turning=turning, push=push).items()}

    def layers(flux, lowest, r=R):
        near = np.clip((1.06 - r) / 0.04, 0, 1)      # nothing sits at the wall
        s = flux / lowest
        return near, np.where(s > 0, s * near, s)

    def swell(s, r, size):
        return np.exp(np.minimum(np.interp(s, S, push / pressure) / size * (r ** 2 - MIDDLE ** 2), 3))

    lean = slope["push"] - push * slope["pressure"] / pressure

    def currents(flux, size):
        """Mean over 16 points in each cell: the plasma ends within one cell, and the ring is sensitive to where."""
        deepest, scaled, rest = -flux.min(), 0, 0
        across, along = np.gradient(flux)
        for i in (-0.375, -0.125, 0.125, 0.375):
            for j in (-0.375, -0.125, 0.125, 0.375):
                r = R + i * can.h
                near, s = layers(flux + i * across + j * along, flux.min(), r)
                inside, s, halo = s > 0, np.clip(s, 0, 1), np.exp(np.clip(s * deepest / HALO, -30, 0))
                swollen = swell(s, r, size)
                scaled = scaled + np.where(inside, r ** 2 * swollen * np.interp(s, S, slope["pressure"]) / deepest + np.interp(s, S, turning) * np.interp(s, S, slope["turning"]) / deepest,
                                           r ** 2 * pressure[0] / HALO * halo * near) / 16
                rest = rest + inside * r ** 2 * (r ** 2 - MIDDLE ** 2) * swollen * np.interp(s, S, lean) / deepest / 16
        return scaled, rest

    def size_for(rest, scaled):
        size = 1.0
        for _ in range(12):
            at = (rest + size * scaled).argmin()
            size, before = (-ring["flux"] - rest.flat[at]) / scaled.flat[at], size
            if abs(size - before) < 1e-9:
                break
        return size

    z = np.broadcast_to(can.z, R.shape)
    flux = -0.17 * (R / 0.72) ** 2 * np.exp(1 - (R / 0.72) ** 2) * np.cos(np.pi * np.clip(z / 1.2, -0.5, 0.5)) + can.vacuum * (R > 0.9)
    size = np.inf
    for _ in range(iterations):
        scaled, rest = map(can.solve, currents(flux, size))
        rest = rest + can.vacuum
        size = size_for(rest, scaled)
        change = rest + size * scaled
        change = (change + change[:, ::-1]) / 2 - flux
        flux = flux + change / 2
        error = abs(change).max()
        if not np.isfinite(error) or size < 0:
            return None
        if error < 1e-4:      # below that single points jump in and out of the plasma
            break
    if error > 1.5e-3:
        return None
    _, s = layers(flux, flux.min())
    inside, halo = np.clip(s / np.maximum(np.hypot(*np.gradient(s)), 1e-3) + 0.5, 0, 1), np.exp(np.clip(s * ring["flux"] / HALO, -30, 0))
    s = np.clip(s, 0, 1)
    radial, axial = can.field(flux)
    return dict(h=can.h, hz=can.hz, r=can.r, z=can.z, top=can.top, volume=can.volume, side=can.side, lid=can.lid, flux=flux, depth=s, radial=radial, axial=axial,
                toroidal=np.sqrt(size) * np.interp(s, S, turning) / R * inside,
                pressure=size * np.interp(s, S, pressure) * halo * swell(s, R, size) + FLOOR,
                density=np.interp(s, S, density) * halo * swell(s, R, size), speed=np.interp(s, S, spin) * inside * R)


def pitch(table, depths):
    """Turns the long way per turn the short way: a wave with n crests around the axis can close on itself where n times the pitch is a whole number."""
    t, s, cell = table["toroidal"], table["depth"], table["h"] * table["hz"]
    a, b = [np.array([(t * np.clip((s - d) / 0.04 + 0.5, 0, 1)).sum() * cell for d in np.asarray(depths) + shift]) for shift in (-0.03, 0.03)]
    return (a - b) / 0.06 / -table["flux"].min() / 2 / np.pi


def rim(table):
    """Outer radius of the closed surfaces at half height."""
    n = len(table["z"])
    flux = PchipInterpolator(np.append(table["r"], WALL), np.append(table["flux"][:, [n // 2, (n - 1) // 2]].mean(1), table["side"][n // 2]))
    return max(r for r in flux.roots(extrapolate=False) if r > 0.5)


def held(table):
    """Net pressure over the strongest field pressure at the wall, and motion over heat.

    In 3D the ring swells by 0.003 and loses 7 % of the pressure while it settles, which squeezes the field between ring and wall.
    """
    p, volume, b2 = table["pressure"], table["volume"], (table["radial"] ** 2 + table["axial"] ** 2 + table["toroidal"] ** 2) / 2
    to_wall = np.minimum(WALL - table["r"][:, None], table["top"] - abs(table["z"]))
    core, near = to_wall > 0.12, to_wall < 0.25
    net = np.maximum(p - np.average(p[~core], weights=volume[~core]), 0) * core
    net = (net ** 2 * volume).sum() / (net * volume).sum()
    order = np.argsort(b2[near])
    share = np.cumsum(volume[near][order])
    strongest = b2[near][order][np.searchsorted(share, 0.995 * share[-1])]
    gap = (table["side"].min() / ((WALL ** 2 - (rim(table) + 0.003) ** 2) / 2)) ** 2 / 2
    motion = (table["density"] * table["speed"] ** 2 / 2 * volume).sum() / (1.5 * p * volume).sum()
    return float(0.93 * net / max(strongest, gap)), float(motion)


def round_part(table):
    """What ripples.surfaces needs."""
    h, hz, z, axial = table["h"], table["hz"], table["z"], table["axial"]
    at_faces = np.concatenate([axial[:, :1], (axial[:, 1:] + axial[:, :-1]) / 2, axial[:, -1:]], 1)
    flux = np.concatenate([np.zeros((1, len(z) + 1)), np.cumsum(at_faces * table["r"][:, None] * h, 0)])
    return dict(r=np.arange(len(table["r"]) + 1) * h, z=np.append(z - hz / 2, z[-1] + hz / 2), flux=flux, toroidal=table["toroidal"],
                pressure=table["pressure"], density=table["density"])


# Found by ring_search with the unevenness of a settled run put in and with a reserve. Calm in a sharp 3D scheme on 96 cells without a controller of its shape; see EXPERIMENTS.md.
RING = dict(
    pressure=[0.0631, 0.0951, 0.1284, 0.1635, 0.1934, 0.2173, 0.3380, 0.5656],      # at DEPTHS; only the shape counts
    toroidal=[0.0231, 0.0493, 0.1484, 0.2898, 0.4448, 0.5367, 0.6302],      # (r times field)^2 at DEPTHS[1:]; only the shape counts
    spin=[-0.1461, -0.2984, -0.4032, -0.6183, -0.9975],      # at SPIN_DEPTHS
    density=[0.7259, 1.3198, 1.6145, 1.6145, 1.6145],      # at DENSITY_DEPTHS
    middle=0.1085, field=0.9919, height=1.1099, flux=0.15003)
