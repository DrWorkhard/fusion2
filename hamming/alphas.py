"""Fusion alpha particles in the vacuum field of a coil set: how many leave the plasma, and how fast.

The guiding centre is followed directly in the field of the (possibly badly built) coils, so magnetic islands and
chaotic field lines are included. All quantities are in SI units at reactor size. No collisions. The field can include
the plasma current (`hamming/plasma.py`); the drift from the pressure gradient itself is neglected.
"""
import numba as nb
import numpy as np
from matplotlib.path import Path
from scipy.spatial import cKDTree

MASS, CHARGE, ENERGY = 6.644657e-27, 2 * 1.602177e-19, 3.52e6 * 1.602177e-19
SPEED = np.sqrt(2 * ENERGY / MASS)
STEP = 0.28  # integration step along the orbit [m]
BR, BPHI, BZ, B, EDGE, DB_DR, DB_DPHI, DB_DZ = range(8)  # channels of the field grid


@nb.njit(parallel=True, fastmath=True, cache=True)
def _biot_savart(points, active, sources, elements):
    """Field at the active points; `elements` are current times length times mu0 / 4 pi. Arrays are (3, n)."""
    out = np.zeros_like(points)
    for i in nb.prange(points.shape[1]):
        if not active[i]:
            continue
        bx = by = bz = np.float32(0)
        for j in range(sources.shape[1]):
            x = points[0, i] - sources[0, j]
            y = points[1, i] - sources[1, j]
            z = points[2, i] - sources[2, j]
            r2 = x * x + y * y + z * z
            w = np.float32(1) / (r2 * np.sqrt(r2))
            bx += (elements[1, j] * z - elements[2, j] * y) * w
            by += (elements[2, j] * x - elements[0, j] * z) * w
            bz += (elements[0, j] * y - elements[1, j] * x) * w
        out[0, i], out[1, i], out[2, i] = bx, by, bz
    return out


@nb.njit(fastmath=True, inline="always")
def _cubic(x):
    """Lagrange weights of the nodes -1, 0, 1, 2."""
    return (-x * (x - 1) * (x - 2) / 6, (x + 1) * (x - 1) * (x - 2) / 2, -(x + 1) * x * (x - 2) / 2, (x + 1) * x * (x - 1) / 6)


@nb.njit(fastmath=True)
def _interpolate(grid, frame, r, phi, z, out):
    """Tricubic interpolation of all channels. Returns False outside the grid."""
    x, y = (r - frame[0]) / frame[2], (z - frame[1]) / frame[2]
    i, j = int(np.floor(x)), int(np.floor(y))
    if i < 1 or j < 1 or i > grid.shape[1] - 3 or j > grid.shape[2] - 3:
        return False
    turns = phi / (2 * np.pi)
    p = (turns - np.floor(turns)) * grid.shape[0]
    k = int(p)
    wr, wz, wp = _cubic(x - i), _cubic(y - j), _cubic(p - k)
    s0 = s1 = s2 = s3 = s4 = s5 = s6 = s7 = 0.0
    for c in range(4):
        plane = (k + c - 1) % grid.shape[0]
        for a in range(4):
            for b in range(4):
                w = wp[c] * wr[a] * wz[b]
                g = grid[plane, i + a - 1, j + b - 1]
                s0 += w * g[0]
                s1 += w * g[1]
                s2 += w * g[2]
                s3 += w * g[3]
                s4 += w * g[4]
                s5 += w * g[5]
                s6 += w * g[6]
                s7 += w * g[7]
    out[0], out[1], out[2], out[3], out[4], out[5], out[6], out[7] = s0, s1, s2, s3, s4, s5, s6, s7
    return True


@nb.njit(fastmath=True)
def _drift(grid, frame, mu, y, f, dy):
    """Guiding-centre velocity for y = (R, phi, Z, parallel speed) in a vacuum field."""
    if not _interpolate(grid, frame, y[0], y[1], y[2], f):
        return False
    r, v, b = y[0], y[3], f[B]
    ur, up, uz = f[BR] / b, f[BPHI] / b, f[BZ] / b
    gr, gp, gz = f[DB_DR], f[DB_DPHI] / r, f[DB_DZ]
    k = MASS / CHARGE * (v * v + mu * b) / (b * b)
    dy[0] = v * ur + k * (up * gz - uz * gp)
    dy[1] = (v * up + k * (uz * gr - ur * gz)) / r
    dy[2] = v * uz + k * (ur * gp - up * gr)
    dy[3] = -mu * (ur * gr + up * gp + uz * gz)
    return True


@nb.njit(parallel=True, fastmath=True, cache=True)
def _trace(grid, frame, start, mu, duration, dt):
    """Time at which each particle crosses the plasma edge, or infinity."""
    lost = np.full(len(start), np.inf)
    for n in nb.prange(len(start)):
        y, f = start[n].copy(), np.empty(8)
        k1, k2, k3, k4 = np.empty(4), np.empty(4), np.empty(4), np.empty(4)
        for step in range(int(duration / dt)):
            inside = _drift(grid, frame, mu[n], y, f, k1) and f[EDGE] < 0
            inside = inside and _drift(grid, frame, mu[n], y + dt / 2 * k1, f, k2)
            inside = inside and _drift(grid, frame, mu[n], y + dt / 2 * k2, f, k3)
            inside = inside and _drift(grid, frame, mu[n], y + dt * k3, f, k4)
            if not inside:
                lost[n] = step * dt
                break
            for a in range(4):
                y[a] += dt / 6 * (k1[a] + 2 * k2[a] + 2 * k3[a] + k4[a])
    return lost


@nb.njit(parallel=True, cache=True)
def _field_lines(grid, frame, starts, turns, steps_per_turn):
    """Field lines from (R, Z) at phi = 0: R, Z, |B| at every step; NaN once a line has left the grid."""
    n_steps, h = turns * steps_per_turn, 2 * np.pi / steps_per_turn
    out = np.full((len(starts), n_steps, 3), np.nan)
    for n in nb.prange(len(starts)):
        r, z, f = starts[n, 0], starts[n, 1], np.empty(8)
        for step in range(n_steps):
            phi, inside, dr, dz, sr, sz = step * h, True, 0.0, 0.0, 0.0, 0.0
            for weight, shift in ((1, 0.0), (2, 0.5), (2, 0.5), (1, 1.0)):
                if not _interpolate(grid, frame, r + shift * h * dr, phi + shift * h, z + shift * h * dz, f):
                    inside = False
                    break
                if shift == 0.0:
                    out[n, step, 0], out[n, step, 1], out[n, step, 2] = r, z, f[B]
                rr = r + shift * h * dr
                dr, dz = rr * f[BR] / f[BPHI], rr * f[BZ] / f[BPHI]
                sr += weight * dr
                sz += weight * dz
            if not inside:
                break
            r += h / 6 * sr
            z += h / 6 * sz
    return out


def _flux(r, z):
    """Toroidal flux through a closed curve, up to a constant: in vacuum the toroidal field falls as 1 / R."""
    return 0.5 * abs(np.sum((np.log(r) + np.log(np.roll(r, -1))) * (np.roll(z, -1) - z)))


class AlphaTracer:
    """Alphas born on one flux surface of the design field, followed in the field of any build of that design.

    `boundary(theta, phi)` returns R and Z of the plasma edge, stellarator symmetric with `nfp` periods.
    """

    def __init__(self, boundary, nfp, design, particles=300, birth_flux=0.25, spacing=0.14, seed=0):
        theta = np.linspace(0, 2 * np.pi, 128, endpoint=False)
        coarse = boundary(np.repeat(theta, 48), np.tile(np.linspace(0, 2 * np.pi / nfp, 48), 128))
        planes = int(np.ceil(2 * np.pi * coarse[0].max() / nfp / (2 * spacing)))
        margin = 8 * spacing
        r = np.arange(coarse[0].min() - margin, coarse[0].max() + margin, spacing)
        half = int(np.ceil((np.abs(coarse[1]).max() + margin) / spacing))
        z = spacing * np.arange(-half, half + 1)  # symmetric, like the device
        self.nfp, self.frame = nfp, np.array([r[0], z[0], spacing])
        self.phi = 2 * np.pi * np.arange(planes * nfp) / (planes * nfp)

        nodes = np.stack(np.meshgrid(r, z, indexing="ij"), -1).reshape(-1, 2)
        edge = np.empty((planes, len(r), len(z)), np.float32)
        for k in range(planes):
            curve = np.stack(boundary(theta, np.full(len(theta), self.phi[k])), 1)
            dense = np.stack([np.interp(np.arange(0, 128, 0.125), np.arange(129), np.r_[c, c[0]]) for c in curve.T], 1)
            distance = cKDTree(dense).query(nodes)[0]
            edge[k] = np.where(Path(curve).contains_points(nodes), -distance, distance).reshape(edge.shape[1:])
        self.edge = np.tile(edge, (nfp, 1, 1))  # signed distance to the plasma edge, negative inside
        near = self.edge < 5.5 * spacing
        self.active = np.logical_or.reduce([np.roll(near, k, 0) for k in range(-2, 3)])
        rr, zz = np.meshgrid(r, z, indexing="ij")
        self.nodes = np.stack([np.multiply.outer(np.cos(self.phi), rr), np.multiply.outer(np.sin(self.phi), rr),
                               np.broadcast_to(zz, self.edge.shape)]).reshape(3, -1).astype(np.float32)
        self.boundary0 = np.stack(boundary(theta, np.zeros(len(theta))), 1)

        self.particles, self.birth_flux, self.seed = particles, birth_flux, seed
        self.design_grid = self.grid(design)
        self.launch(self.design_grid)

    def grid(self, coils):
        """Field, its strength and gradient, and the distance to the edge on the cylindrical grid."""
        sources = coils.points.reshape(-1, 3).T.astype(np.float32)
        elements = coils.tangents * coils.currents[:, None, None] * 1e-7 / coils.points.shape[1]
        field = _biot_savart(self.nodes, self.active.ravel(), np.ascontiguousarray(sources),
                             np.ascontiguousarray(elements.reshape(-1, 3).T.astype(np.float32)))
        bx, by, bz = field.reshape(3, *self.edge.shape)
        cos, sin = np.cos(self.phi)[:, None, None], np.sin(self.phi)[:, None, None]
        strength = np.sqrt(bx**2 + by**2 + bz**2)
        out = np.empty((*self.edge.shape, 8), np.float32)
        for channel, value in ((BR, bx * cos + by * sin), (BPHI, by * cos - bx * sin), (BZ, bz), (B, strength), (EDGE, self.edge)):
            out[..., channel] = value
        return self.add_gradient(out)

    def add_gradient(self, grid):
        """Fill in the derivatives of the field strength."""
        strength = grid[..., B]
        for channel, axis, step in ((DB_DPHI, 0, self.phi[1]), (DB_DR, 1, self.frame[2]), (DB_DZ, 2, self.frame[2])):
            near, far = (np.roll(strength, -k, axis) - np.roll(strength, k, axis) for k in (1, 2))
            grid[..., channel] = (8 * near - far) / (12 * step)
        return grid

    def launch(self, grid):
        """Place the alphas uniformly in volume on a flux surface of this field, with isotropic velocities."""
        rng = np.random.default_rng(self.seed)
        per_turn = 2 * len(self.phi)
        r, z = self.boundary0.T
        midplane = r[z * np.roll(z, -1) <= 0]
        centre, outer = (midplane.min() + midplane.max()) / 2, midplane.max()
        for _ in range(8):  # the magnetic axis is the centre of every surface around it
            points = _field_lines(grid, self.frame, np.array([[centre, 0.0]]), 24, per_turn)[0, :: per_turn // self.nfp]
            low = points[np.abs(points[:, 1]) <= 0.35 * np.nanmax(np.abs(points[:, 1])) + 1e-9, 0]
            centre = (low.min() + low.max()) / 2
        offsets = np.linspace(0.08, 0.95, 24) * (outer - centre)
        starts = np.stack([centre + offsets, np.zeros(24)], 1)
        lines = _field_lines(grid, self.frame, starts, 60, per_turn)[:, :: per_turn // self.nfp]
        flux = np.full(24, np.nan)
        for k, p in enumerate(lines):
            if np.isfinite(p).all():
                p = p[np.argsort(np.arctan2(p[:, 1], p[:, 0] - centre))]
                flux[k] = _flux(p[:, 0], p[:, 1]) / _flux(r, z)
        closed = np.isfinite(flux)
        start = centre + np.interp(self.birth_flux, np.maximum.accumulate(flux[closed]), offsets[closed])
        line = _field_lines(grid, self.frame, np.array([[start, 0.0]]), 200, per_turn)[0]
        if not np.isfinite(line).all():
            raise ValueError("the design has no closed flux surface at the birth position")
        volume = np.cumsum(line[:, 0] ** 2)  # volume per step is dl / B = R dphi / B_phi, and B_phi ~ 1 / R
        k = np.searchsorted(volume / volume[-1], rng.uniform(size=self.particles))
        pitch = rng.uniform(-1, 1, self.particles)
        self.start = np.stack([line[k, 0], 2 * np.pi * k / per_turn, line[k, 1], SPEED * pitch], 1)
        self.mu = SPEED**2 * (1 - pitch**2) / (2 * line[k, 2])

    def loss_times(self, coils=None, duration=0.005):
        """Time at which each alpha leaves the plasma [s]; infinity if it stays."""
        return self.follow(self.design_grid if coils is None else self.grid(coils), duration)

    def follow(self, grid, duration):
        """Same for any field on the grid, for example one that includes the plasma current."""
        highest = grid[..., B][self.edge < 0].max()
        reflected = np.flatnonzero(self.mu * highest > 0.985 * SPEED**2 / 2)  # all others circulate and stay confined
        lost = np.full(len(self.mu), np.inf)
        lost[reflected] = _trace(grid, self.frame, self.start[reflected], self.mu[reflected], duration, STEP / SPEED)
        return lost
