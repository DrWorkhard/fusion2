"""The spinning ring held in a steady state, with controllers that see only the wall and hold the tilt and the oval.

Mass, spin, heat, trapped poloidal flux and pitch are held from outside; that stands for fuelling, a voltage at the edge or beams, and current drive.
Transverse vectors and all signals of the tilt are complex numbers, x + iy; those of the oval turn twice as fast.
"""
import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.linalg import block_diag, solve_discrete_are

from hamming.fluid3d import cell_field, pressure, run
from hamming.spinning_ring import CALM, FLOOR, SpinningRing, fourfold

# The start is bred. Held afterwards: heat (relative to the start, sets the pressure), mass, the angular velocity, and the pitch, which is driven
# towards a line from pitch_edge to pitch_centre and gets part of the way. The spin is spin_edge in the outer fifth and rises to spin_centre:
# the sliding layers calm fine ripples and most large deformations.
STEADY = {**CALM, "twist": 0.59, "p_edge": 2.13, "p_hollow": 0.72, "f_edge": 2.09, "f_hollow": 0.98, "height": 0.65, "length": 0.45,
          "rotation": -1.3, "heat": 2.4, "mass": 2.53, "spin_edge": -0.65, "spin_centre": -1.05, "pitch_edge": 0.60, "pitch_centre": 0.8}
STEP = 0.05
STIFF = 0.2         # depth of the outer layer that turns like a solid body
POLOIDAL = 1.05     # share of the starting flux that is held
SHELLS = np.linspace(0, 1, 21)   # depths at which spin and flow are held
SPIN_GAIN = 0.8     # share of the missing spin that is given back at once, four times per Alfven time; with 0.1 the edge drags, the push grows and overshoots
PITCH_RATE = 0.1    # largest relative change per Alfven time that the drive of the pitch makes
DEPTHS = (0, 0.05, 0.15, 0.25, 0.35, 0.45, 0.55, 0.65, 0.75, 0.85, 0.95, 1)   # from the edge of the closed surfaces to their centre
PRESSURE = (0.5, 0.8, 0.8, 0.8, 0.8, 0.95, 1.1, 1.25, 1.4, 1.5, 1.55, 1.55)   # held there, relative; density is even
FOLDS = {"tilt": 1, "oval": 2, "triangle": 3}                                # waves around the axis; one controller for each
COILS = {"tilt": ("transverse", "slanted"), "oval": ("stretching", "twisting"),
         "triangle": ("pressing", "wringing")}                                    # what the controller can do
PUSHES = {"tilt": ("tilt", "shift"), "oval": ("stretch", "twist"), "triangle": ("press", "wring")}   # what else it is taught
ORDER = {"tilt": 12, "oval": 12, "triangle": 8}                              # of the linear model; higher ones find a triangle that is not there


class SteadyRing(SpinningRing):
    def __init__(self, genes, cells):
        super().__init__(genes, cells)
        self.genes, self.steps = genes, 0
        box, wall = self.box, genes["wall"]
        x, y, z = box.cells
        self.r = np.hypot(x, y)
        self.cos, self.sin = x / np.maximum(self.r, 1e-9), y / np.maximum(self.r, 1e-9)
        near = self.room & (box.to_wall < 0.15) & (abs(z) < 0.2)
        self.b0 = abs(cell_field(self.b)[2][near].mean())
        self._make_coils()
        top = abs(z[self.room]).max() - 1.5 * box.h
        side, lid = self.room & (self.r > wall - 2.2 * box.h), self.room & (self.r > 0.3) & (self.r < 0.8)
        self.probe_cells = [np.nonzero(q) for q in (side & (abs(z) < 0.15), side & (z > 0.25) & (z < 0.55), side & (z < -0.25) & (z > -0.55),
                                                    lid & (z > top), lid & (z < -top))]
        across = np.hypot(*np.meshgrid(box.centres[0], box.centres[1], indexing="ij"))
        self.edges_r = np.arange(int(1.45 * wall / box.h) + 2) * box.h
        self.column = (across / box.h).astype(int).ravel()
        self.in_column = np.maximum(np.bincount(self.column, minlength=len(self.edges_r) + 99), 1)
        self.depths, self.profile, self.thickness = DEPTHS, PRESSURE, np.ones(len(SHELLS))       # density of the shells, relative
        self.held = dict(mass=0.93 * genes["mass"], heat=0.93 * genes["heat"] * self.start["heat"] / 1.5, flux=POLOIDAL * self._poloidal_flux().min())
        self.torque = np.zeros((2, len(SHELLS)))

    # --- the steady state ---------------------------------------------------------------------------------------------------------
    def step(self):
        self.u, self.b = run(self.u, self.b, self.box.sink, self.box.h, STEP, pressure_floor=FLOOR)
        self.time += STEP
        self.steps += 1
        if self.steps % 5 == 0:
            self._hold_profiles()
            self._hold_spin()
        if self.steps % 20 == 0:
            self._drive_poloidal(self.held["flux"])
            self._drive_pitch()

    def _shells(self, f, weight=1.0):
        """Mean over the closed surfaces near each of the SHELLS; f on (r, z)."""
        depth = self._depth()
        near = np.maximum(1 - abs(depth[..., None] - SHELLS) / SHELLS[1], 0) * ((depth > 0.02) * (self.edges_r[:-1, None] + self.box.h / 2) * weight)[..., None]
        return (near * f[..., None]).sum((0, 1)) / np.maximum(near.sum((0, 1)), 1e-9)

    def _hold_profiles(self):
        """Fuel and heat, or drain, every closed surface as a whole towards its share of the mass and heat inside.

        Not cell by cell: in a spinning ring the pressure grows outwards along each surface, and evening that out stirs the plasma.
        What is added is round. In proportion to the local pressure it would feed every deformation as well.
        """
        depth, h = self._depth(), self.box.h
        inside = np.clip((depth - 0.02) / 0.06, 0, 1)
        volume = inside * 2 * np.pi * (self.edges_r[:-1, None] + h / 2) * h ** 2
        p = np.maximum(pressure(self.u, self.b) - FLOOR, 0)
        mass = self._columns(self.u[0])
        fuel = self.thickness * self.held["mass"] / (np.interp(depth, SHELLS, self.thickness) * volume).sum() / np.maximum(self._shells(mass), 1e-3)
        fuel = self._on_cells(np.interp(depth, SHELLS, np.clip(fuel - 1, -0.2, 0.2) * (SHELLS > 0.08)) / 4 * inside)      # the edge may thin out
        wanted = np.interp(SHELLS, self.depths, self.profile)
        wanted *= self.held["heat"] / (np.interp(depth, SHELLS, wanted) * volume).sum()
        heat = np.clip(wanted / np.maximum(self._shells(self._columns(p)), 1e-4) - 1, -0.3, 0.5)
        heat = self._on_cells(np.interp(depth, SHELLS, heat) / 2 * inside)
        # electrons carry heat along the field at once, so that a surface has one temperature
        p_round = self._columns(p)
        even = np.interp(depth, SHELLS, self._shells(p_round) / np.maximum(self._shells(mass), 1e-3)) * mass - p_round
        self.u = self.u.copy()
        fuel = fuel * self._on_cells(mass)
        self._change(self.u[1:4] / self.u[0] * fuel, fuel)
        self.u[4] += (1.5 * (self._on_cells(p_round) * heat + self._on_cells(even / 2 * inside))).astype(self.u.dtype)

    def _on_cells(self, f):
        """From the table on (r, z) to the cells."""
        r, z = self.edges_r[:-1] + self.box.h / 2, self.box.centres[2]
        at = RegularGridInterpolator((r, z), f, bounds_error=False, fill_value=0)
        return at((np.maximum(self.r, r[0]), np.broadcast_to(z, self.r.shape)))

    def wanted_spin(self, depth):
        """Angular velocity at this depth, and its change per unit of depth."""
        rise = (self.genes["spin_centre"] - self.genes["spin_edge"]) / (1 - STIFF)
        return self.genes["spin_edge"] + rise * np.clip(depth - STIFF, 0, 1 - STIFF), np.where(depth > STIFF, rise, 0.0)

    def wanted_pitch(self, levels):
        return self.genes["pitch_edge"] + (self.genes["pitch_centre"] - self.genes["pitch_edge"]) * levels

    def _hold_spin(self):
        """Turn each closed surface as a whole and stop the flow along the field lines, gently: an even push that grows as long as something is missing.

        In a real plasma collisions stop the flow the short way within milliseconds. Here nothing does, and it would grow to half the speed of
        the spin. Setting the spin point by point instead breeds round stripes two cells wide, which then drive every other deformation.
        """
        depth, r, field = self._depth(), (self.edges_r[:-1] + self.box.h / 2)[:, None], cell_field(self.b)
        on = np.maximum(1 - abs(depth[..., None] - SHELLS) / SHELLS[1], 0) * (depth > 0.02)[..., None] * r[..., None]

        def missing(lost, weight):
            share = (on * lost[..., None]).sum((0, 1)) / np.maximum((on * weight[..., None]).sum((0, 1)), 1e-9)
            return np.convolve(np.pad(share * (SHELLS > 0.12), 1, mode="edge"), [0.25, 0.5, 0.25], "valid")       # the edge rubs on the exhaust and may lag

        def outward(v):
            return self._columns(v[0] * self.cos + v[1] * self.sin)
        mass, field_r, field_z = self._columns(self.u[0]), outward(field), self._columns(field[2])
        inertia = mass * r ** 2
        spin = missing(self.wanted_spin(depth)[0] * inertia - self._columns(self.cos * self.u[2] - self.sin * self.u[1]) * r, inertia)
        flow = missing(-outward(self.u[1:3]) * field_r - self._columns(self.u[3]) * field_z, mass * (field_r ** 2 + field_z ** 2))
        now = np.stack([spin, flow])
        self.torque = self.torque + SPIN_GAIN / 160 * now
        turn, along = [self._on_cells(np.interp(depth, SHELLS, push) * np.clip((depth - 0.03) / 0.05, 0, 1)) for push in SPIN_GAIN * now + self.torque]
        x, y, _ = self.box.cells
        self.u = self.u.copy()
        self._change(self.u[0] * (turn * np.stack([-y, x, 0 * x]) + along * field))

    def _depth(self):
        """0 at the edge of the closed surfaces, 1 at their centre; on (r, z)."""
        psi = self._poloidal_flux()
        middle = (psi[:-1, :-1] + psi[1:, :-1] + psi[:-1, 1:] + psi[1:, 1:]) / 4
        return np.where(self.edges_r[:-1, None] < 1.04, np.maximum(middle / middle.min(), 0), 0)

    def _add_field(self, extra):
        before = (cell_field(self.b) ** 2).sum(0) / 2
        self.b = self.b + extra
        self.u = self.u.copy()
        self.u[4] += (cell_field(self.b) ** 2).sum(0) / 2 - before

    def _columns(self, f):
        """Mean of f over the angle, on (r, z)."""
        n = len(self.edges_r) - 1
        return np.stack([np.bincount(self.column, f[:, :, k].ravel(), len(self.in_column))[:n] / self.in_column[:n] for k in range(f.shape[2])], 1)

    def _poloidal_flux(self):
        """Over 2 pi, on the edges in r and the faces in z; negative where it is trapped."""
        rings = self._columns(self.b[2][:-1, :-1]) * (self.edges_r[:-1, None] + self.box.h / 2) * self.box.h
        return np.concatenate([np.zeros((1, rings.shape[1])), np.cumsum(rings, 0)])

    def _toroidal_field(self):
        f = cell_field(self.b)
        t = self._columns(self.cos * f[1] - self.sin * f[0])
        t[self.edges_r[:-1] + self.box.h / 2 > 1.04] = 0
        return t

    def _drive_poloidal(self, target):
        psi = self._poloidal_flux()
        extra = np.where(psi < 0, psi / psi.min(), 0) * (target - psi.min())
        extra[self.edges_r > 1.02] = 0
        at = RegularGridInterpolator((self.edges_r, self.box.faces[2]), extra, bounds_error=False, fill_value=0)
        a = []
        for c in range(2):
            x, y, z = self.box.edges(c)
            r = np.maximum(np.hypot(x, y), 1e-6)
            a.append(at((r, z)) / r ** 2 * (-y if c == 0 else x))
        self._add_field(self.box.curl([*a, 0 * self.box.edges(2)[0]]))

    def _drive_pitch(self):
        """Add or remove toroidal field, surface by surface."""
        levels, pitch = self.pitch()
        change = np.clip(self.wanted_pitch(levels) / np.maximum(pitch, 0.05) - 1, -0.05, 0.05) * PITCH_RATE / 0.05
        change = np.convolve(np.pad(change, 2, mode="edge"), np.ones(5) / 5, "valid")
        depth, t = self._depth(), self._toroidal_field()
        extra = t * np.interp(depth, levels, change) * np.clip((depth - 0.02) / 0.05, 0, 1)
        stream = np.concatenate([np.cumsum(extra[::-1] * self.box.h, 0)[::-1], np.zeros((1, t.shape[1]))])
        at = RegularGridInterpolator((self.edges_r, self.box.centres[2]), stream, bounds_error=False, fill_value=0)
        x, y, z = self.box.edges(2)
        self._add_field(self.box.curl([0 * self.box.edges(0)[0], 0 * self.box.edges(1)[0], at((np.hypot(x, y), z))]))

    def pitch(self):
        """Turns the short way per turn the long way (safety factor q), from the edge of the closed surfaces to their centre."""
        depth, h = self._depth(), self.box.h
        levels = np.linspace(0.02, 1, 26)
        t = self._toroidal_field()
        flux = [(t * np.clip((depth - q) / 0.04 + 0.5, 0, 1)).sum() * h * h for q in levels]
        return levels[1:-1], abs(np.gradient(flux, levels) / self._poloidal_flux().min() / 2 / np.pi)[1:-1]

    def motion_share(self):
        """Energy of motion over heat, inside the plasma."""
        p = np.maximum(pressure(self.u, self.b) - FLOOR, 0) * self.core
        return float((self._kinetic() * self.core).sum() / (1.5 * p.sum()))

    # --- what the controller sees and does ------------------------------------------------------------------------------------------
    def _make_coils(self):
        """Currents in the metal wall. `transverse` makes the uniform field (1, 0, 0), `slanted` (z, 0, x), `stretching` (x, -y, 0),
        `twisting` one that also changes sign with z; `pressing` and `wringing` are the same with three waves. Each comes in two directions."""
        metal, on = self.box.sink < 0, []
        for c in range(3):
            q = np.zeros([n + (i != c) for i, n in enumerate(metal.shape)], bool)
            a, b = [i for i in range(3) if i != c]
            for i in (0, 1):
                for j in (0, 1):
                    at = [slice(None)] * 3
                    at[a], at[b] = slice(i, metal.shape[a] + i), slice(j, metal.shape[b] + j)
                    q[tuple(at)] |= metal
            on.append(q)
        (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = [self.box.edges(c) for c in range(3)]
        curl, cube = self.box.curl, (x2 + 1j * y2) ** 3 / 3 * on[2]
        none = [0 * x0, 0 * x1]
        self.coils = {
            "transverse": (curl([0 * x0, 0 * x1, y2 * on[2]]), curl([0 * x0, 0 * x1, -x2 * on[2]])),
            "slanted": (curl([0 * x0, (x1 ** 2 - z1 ** 2) / 2 * on[1], 0 * x2]), curl([-(y0 ** 2 - z0 ** 2) / 2 * on[0], 0 * x1, 0 * x2])),
            "stretching": (curl([0 * x0, 0 * x1, x2 * y2 * on[2]]), curl([0 * x0, 0 * x1, (y2 ** 2 - x2 ** 2) / 2 * on[2]])),
            "twisting": (curl([(y0 ** 3 / 3 - y0 * z0 ** 2) * on[0], (x1 ** 3 / 3 - x1 * z1 ** 2) * on[1], 0 * x2]),
                         curl([(x0 * z0 ** 2 - x0 * y0 ** 2 / 2) * on[0], (x1 ** 2 * y1 / 2 - y1 * z1 ** 2) * on[1], 0 * x2])),
            "pressing": (curl([*none, cube.imag]), curl([*none, -cube.real])),
            "wringing": (curl([*none, z2 * cube.imag]), curl([*none, -z2 * cube.real]))}

    def push(self, coil, amount):
        """Change the current of a coil set by `amount` (complex, in units of the field at the wall)."""
        along_x, along_y = self.coils[coil]
        self._add_field(self.b0 * (amount.real * along_x + amount.imag * along_y))

    def probes(self, kind):
        """Five signals from the field at the wall that see only one kind of deformation."""
        f = cell_field(self.b)
        s = []
        for k, at in enumerate(self.probe_cells):
            v = f[2][at] if k < 3 else f[0][at] * self.cos[at] + f[1][at] * self.sin[at]
            s.append((v * (self.cos[at] + 1j * self.sin[at]) ** FOLDS[kind]).mean() / self.b0)
        return np.array([s[0], s[1] + s[2], s[1] - s[2], s[3] - s[4], s[3] + s[4]])

    def tilt_and_shift(self):
        """Of the current and of the pressure inside; not visible to the controller."""
        h, f = self.box.h, cell_field(self.b)
        x, y, z = self.box.cells
        core = self.box.to_wall > 1.5 * h
        p = np.maximum(pressure(self.u, self.b) - FLOOR, 0)
        slope = [np.gradient(f[c], h) for c in range(3)]
        j = np.stack([slope[2][1] - slope[1][2], slope[0][2] - slope[2][0], slope[1][0] - slope[0][1]])
        j = j * core * np.minimum(p / (0.2 * (p * core).max()), 1)
        m = np.array([(y * j[2] - z * j[1]).sum(), (z * j[0] - x * j[2]).sum(), (x * j[1] - y * j[0]).sum()])
        p = p * self.core
        return np.array([(m[0] + 1j * m[1]) / m[2], (p * (x + 1j * y)).sum() / p.sum()])

    def inside(self, kind):
        """The deformation itself; not visible to the controller."""
        if kind == "tilt":
            return self.tilt_and_shift()
        x, y, z = self.box.cells
        p = np.maximum(pressure(self.u, self.b) - FLOOR, 0) * self.core
        p = p / p.sum() * (x + 1j * y) ** FOLDS[kind]
        return np.array([p.sum() / 0.3, (p * z).sum() / 0.1])

    def shove(self, name, speed):
        x, y, z = self.box.cells
        w = (x + 1j * y) ** 2
        v = {"press": (w.real, -w.imag, 0 * x), "wring": (z * w.real, -z * w.imag, (w * (x + 1j * y)).real / 3),
             "tilt": (z, 0 * x, -x), "shift": (1 + 0 * x, 0 * x, 0 * x), "stretch": (x, -y, 0 * x), "twist": (2 * x * z, -2 * y * z, x * x - y * y)}[name]
        v = speed * np.exp(-2 * (x * x + y * y + z * z)) * np.stack(v)
        self.u = self.u.copy()
        self._change(self.u[0] * v)

    def make_round(self):
        """Remove n = 1, 2, 3 and 5."""
        self.b = fourfold(self.b)
        total, turned = self.u.copy(), self.u
        for _ in range(3):
            turned = turned.swapaxes(1, 2)[:, ::-1]
            turned = np.stack([turned[0], -turned[2], turned[1], turned[3], turned[4]])
            total += turned
        self.u = total / 4

    def save(self, name):
        np.savez(name, u=self.u, b=self.b, time=self.time, steps=self.steps, torque=self.torque)

    def load(self, name):
        with np.load(name) as d:
            self.u, self.b, self.time, self.steps = d["u"].copy(), d["b"].copy(), float(d["time"]), int(d["steps"])
            self.torque = d["torque"].copy()


# --- learning a linear model and the controller from it -------------------------------------------------------------------------------
EVERY = 2           # steps between two actions
SLOWDOWN = 0.05     # responses are weighted with exp(-SLOWDOWN t), since some of them grow; larger values miss the slow modes


def response(ring, kind, cause, amount=0.002, duration=24):
    """What the probes and the deformation do after one push, per 0.002. `ring` must be round and is changed."""
    if cause in COILS[kind]:
        ring.push(cause, amount + 0j)
    else:
        ring.shove(cause, amount)
    rows = []
    for _ in range(round(duration / STEP / EVERY)):
        for _ in range(EVERY):
            ring.step()
        rows.append(np.concatenate([ring.probes(kind), ring.inside(kind)]))
    return np.array(rows) / 0.002


def linear_model(responses, order=12):
    """Eigensystem realisation: x' = A x + B u, y = C x with the given impulse responses, one per input."""
    dt = EVERY * STEP
    h = np.stack(responses, 2)
    h = h * np.exp(-SLOWDOWN * dt * np.arange(1, len(h) + 1))[:, None, None]
    n, (outputs, inputs) = len(h) // 2, h.shape[1:]
    blocks = [np.block([[h[i + j + k] for j in range(n - 1)] for i in range(n)]) for k in (0, 1)]
    left, s, right = np.linalg.svd(blocks[0], full_matrices=False)
    left, right, root = left[:, :order], right[:order], np.sqrt(s[:order])
    grow = np.exp(SLOWDOWN * dt)
    a = (left / root).conj().T @ blocks[1] @ (right.conj().T / root)
    return a * grow, (root[:, None] * right)[:, :inputs] * grow, (left * root)[:outputs]


class Controller:
    """Linear-quadratic regulator with a Kalman filter. A high `noise` makes it gentle. `drift` is how much a growing deformation may stray from
    the model: without it the controller fails as soon as the deformation turns 0.1 per Alfven time faster or slower than taught."""

    def __init__(self, responses, noise=3.0, drift=10.0, effort=10.0, order=12, limit=0.15):
        a, b, c = linear_model(responses, order)
        dt, n, k, seen = EVERY * STEP, len(a), 2, 5
        c_seen, c_wanted = c[:seen], np.concatenate([c[seen:], np.zeros((len(c) - seen, k))], 1)
        a_all, b_all = block_diag(a, np.eye(k)), np.concatenate([b[:, :k], np.eye(k)])   # the state includes the coil currents
        cost = c_wanted.conj().T @ c_wanted + np.diag([1e-9] * n + [1.0] * k)
        weight = np.eye(k) * effort / dt
        x = solve_discrete_are(a_all, b_all, cost, weight)
        self.gain = np.linalg.solve(weight + b_all.conj().T @ x @ b_all, b_all.conj().T @ x @ a_all)
        shaken = (b[:, k:] @ b[:, k:].conj().T + 0.09 * b[:, :k] @ b[:, :k].conj().T) * dt + 1e-6 * np.eye(n)
        turns, modes = np.linalg.eig(a)
        strays = drift * modes[:, np.log(abs(turns)) > 0.02 * dt]
        shaken = shaken + strays @ strays.conj().T * dt
        y = solve_discrete_are(a.conj().T, c_seen.conj().T, shaken, noise ** 2 * np.eye(seen))
        self.filter = y @ c_seen.conj().T @ np.linalg.inv(c_seen @ y @ c_seen.conj().T + noise ** 2 * np.eye(seen))
        self.a, self.b, self.c, self.limit = a, b[:, :k], c_seen, limit
        self.x, self.current = np.zeros(n, complex), np.zeros(k, complex)

    def act(self, signals):
        """Takes the probes, returns the change of the two coil currents."""
        x = self.x + self.filter @ (signals - self.c @ self.x)
        wanted = self.current - self.gain @ np.concatenate([x, self.current])
        wanted *= np.minimum(1, self.limit / np.maximum(abs(wanted), 1e-12))
        change, self.current = wanted - self.current, wanted
        self.x = self.a @ x + self.b @ change
        return change
