"""A plasma ring in a round metal can, whose tilt is delayed by twist, a close wall and driven rotation, in 3D magnetohydrodynamics.

Lengths are in plasma radii. Time is in Alfven times of one radius in the mean field at the start with density 1.
"""
import numpy as np

from hamming.fluid3d import LONGEST, Box, cell_field, conserved, pressure, run
from hamming.ring_plasma import S, ring_potential, solve_ring

FLOOR = 2e-3   # pressure of the empty space
# twist, p_*, f_*, mirror, length: see solve_ring; height: of the can over its width; wall: radius of the can
# rotation, shear: sound speeds at radius 1, along: flow along the field; density: exponent, 0 for uniform
RANGES = {
    "twist": (0.1, 0.9), "p_edge": (0, 3), "p_hollow": (0, 1.4), "f_edge": (0, 3), "f_hollow": (-1, 1.6), "height": (0.3, 0.75),
    "length": (0.18, 0.6), "wall": (1.08, 1.5), "rotation": (-3, 3), "shear": (-3, 3), "along": (-1, 1), "density": (0, 1), "mirror": (-0.3, 0.3)}
# the longest-lived ring so far: bred, then without the genes that turned out not to matter
CALM = dict(twist=0.2, p_edge=1.58, p_hollow=0.0, f_edge=0.40, f_hollow=0.33, height=0.69, length=0.25, wall=1.08, rotation=-1.3,
            shear=0.0, along=0.0, density=0.0, mirror=0.0)


def fourfold(b):
    """Mean of the field and its quarter turns: keeps the axisymmetric part and removes n = 1, 2, 3, 5 exactly."""
    total, turned = b.copy(), b
    for _ in range(3):
        old, turned = turned, np.zeros_like(b)
        turned[0][:, :-1] = -old[1][:-1, ::-1].swapaxes(0, 1)
        turned[1][:-1] = old[0][:, -2::-1].swapaxes(0, 1)
        turned[2][:-1, :-1] = old[2][:-1, -2::-1].swapaxes(0, 1)
        total += turned
    return total / 4


class SpinningRing:
    def __init__(self, genes, cells, push=1.0, wall_time=None, shell=0.14, gap=0.4):
        """Raises ValueError if there is no equilibrium. push: strength of the first kick, 1 is a tenth of the sound speed.

        wall_time: radius times thickness over resistivity of the can, None for a perfect conductor. Behind a resistive can of
        thickness `shell` follow a gap and a perfect conductor. Outside coils hold the axisymmetric part of the field.
        """
        g = genes
        h = 2 * g["wall"] / (cells - 2)
        nz = int(np.clip(2 * round(cells * g["height"] / 2), 12, LONGEST))
        ring = solve_ring(g["twist"], nz * h, g["mirror"], (g["p_edge"], g["p_hollow"]), (g["f_edge"], g["f_hollow"]), g["length"])
        if ring is None:
            raise ValueError("no equilibrium")
        extra = round((shell + gap) / h) if wall_time else 0
        self.box = box = Box(cells + 2 * extra, nz + 2 * extra, h, g["wall"], nz * h)
        self.x, self.y, z = box.cells
        self.eta = None
        if wall_time:   # the gap: as resistive as the time step allows
            self.eta = np.where(box.to_wall > -shell, g["wall"] * shell / wall_time, 1.5 * h)
        r = np.hypot(self.x, self.y)
        b = box.curl(ring_potential(ring, box))
        field = cell_field(b)
        strongest = np.sqrt((field ** 2).sum(0).max())
        s = ring.s(r, z)
        p = np.interp(s, S, ring.pressure)
        sound = np.sqrt(5 / 3 * max(p.max(), 0.02 * strongest ** 2))
        inside = np.minimum(s / 0.1, 1)
        omega = sound * (g["rotation"] + g["shear"] * (s - 0.5)) * inside
        v = np.stack([-self.y * omega, self.x * omega, 0 * z]) + g["along"] * sound * inside * field / strongest
        kick = 0.1 * push * sound * np.exp(-2 * (r ** 2 + z ** 2))   # turns the ring over, plus noise
        v += kick * np.stack([np.sin(2 * z), 0.5 * np.cos(2 * z), -self.x])
        v += 0.03 * sound * np.random.default_rng(0).normal(size=v.shape) * (s > 0)
        density = np.maximum(p / max(p.max(), 1e-9), 0.1) ** g["density"]
        scale = 1 / np.sqrt((field ** 2).sum(0)[box.to_wall > 0].mean())
        self.u = conserved(density, v * scale * (box.sink == 0), p * scale ** 2 + FLOOR, b * scale)
        self.b, self.time, self.work = b * scale, 0.0, 0.0
        self.room, self.core = box.to_wall > 0, box.to_wall > 0.12
        middle = abs(z) < h
        self.radii = box.centres[0][box.shape[0] // 2:]
        self.radii = self.radii[self.radii < g["wall"]]
        self.rings = [(abs(r - q) < h) & middle for q in self.radii]
        self.start = self.measure()

    def _spin(self):
        return float(((self.x * self.u[2] - self.y * self.u[1]) * self.room).sum() / (self.u[0] * self.room).sum())

    def measure(self):
        """net: mean pressure above that at the wall, weighted with itself; coil: strongest field pressure near the wall."""
        f, volume = cell_field(self.b), self.box.h ** 3
        p = np.maximum(pressure(self.u, self.b) - FLOOR, 0)
        b2 = (f ** 2).sum(0) / 2
        net = np.maximum(p - p[self.room & ~self.core].mean(), 0) * self.core
        total = max(net.sum(), 1e-9)
        angle = np.arctan2(self.y, self.x)
        modes = [np.sqrt((abs((f[2] * self.room * np.exp(-1j * n * angle)).sum((0, 1))) ** 2).sum()) for n in range(6)]
        return dict(
            time=self.time, net=float((net ** 2).sum() / total), coil=float(np.percentile(b2[self.room & (self.box.to_wall < 0.25)], 99.5)),
            inner=float((net * b2).sum() / total), heat=float(1.5 * p[self.room].sum() * volume),
            motion=float((0.5 * (self.u[1:4] ** 2).sum(0) / self.u[0])[self.room].sum() * volume),
            trapped=float(np.cumsum(np.array([f[2][q].mean() for q in self.rings]) * self.radii * self.box.h).min()),
            mass=float(self.u[0][self.room].sum() * volume), spin=self._spin(), work=self.work, modes=[float(m / modes[0]) for m in modes[1:]])

    def score(self, now):
        """Share of the trapped flux that is left, and held pressure over the strongest field pressure the coils must supply."""
        return max(0.0, min(1.0, now["trapped"] / self.start["trapped"])), now["net"] / max(now["coil"], self.start["coil"], now["inner"])

    def _kinetic(self):
        return 0.5 * (self.u[1:4] ** 2).sum(0) / self.u[0]

    def _refuel(self, mass):
        """Add cold plasma that moves with the hot one."""
        missing = mass - self.u[0][self.room].sum() * self.box.h ** 3
        if missing > 0:
            p = np.maximum(pressure(self.u, self.b) - FLOOR, 0) * self.core
            new = p / p.sum() * missing / self.box.h ** 3
            self._change(self.u[1:4] * new / self.u[0], new)

    def _torque(self, spin):
        """Rigid kick that restores the angular momentum per mass."""
        weight = self.u[0] * self.room
        omega = (spin - self._spin()) * weight.sum() / (weight * (self.x ** 2 + self.y ** 2)).sum()
        self._change(omega * weight * np.stack([-self.y, self.x, 0 * self.x]))

    def _change(self, momentum, mass=0.0):
        before = self._kinetic()
        self.u[0] += mass
        self.u[1:4] += momentum
        gain = self._kinetic() - before
        self.u[4] += gain
        self.work += float(gain.sum() * self.box.h ** 3)

    def advance(self, duration, drive=0.0, mass=0.0):
        """drive: angular momentum per mass to hold, over that at the start (0: let it coast); mass: refuel to at least this mass."""
        step = 0.25 if drive or mass or self.eta is not None else duration
        for _ in range(round(duration / step)):
            held = None if self.eta is None else fourfold(self.b)
            self.u, self.b = run(self.u, self.b, self.box.sink, self.box.h, step, pressure_floor=FLOOR, eta=self.eta, held=held)
            if mass:
                self._refuel(mass)
            if drive:
                self._torque(drive * self.start["spin"])
        self.time += duration
        return self.measure()
