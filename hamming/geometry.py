"""Plasma surface, main coils and correction loops of the reference design.

All lengths are in units of the major radius, so R = 1. Coils are closed filaments, stored as sampled
points and tangents with shape (coil, sample, 3).
"""
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import simsopt
from simsopt.geo import SurfaceRZFourier

from hamming.field import field

DATA = Path(__file__).resolve().parent.parent / "data"
VMEC_INPUT = DATA / "input.LandremanPaul2021_QA"

LOOP_RADIUS = 0.06
LOOP_OFFSET = 0.35  # distance of the loop centres from the plasma surface
LOOP_GRID = (12, 8)  # toroidal, poloidal


@dataclass(frozen=True)
class Coils:
    points: np.ndarray
    tangents: np.ndarray
    currents: np.ndarray

    def __add__(self, other):
        return Coils(*(np.concatenate(pair) for pair in zip(self.parts(), other.parts())))

    def parts(self):
        return self.points, self.tangents, self.currents

    def with_currents(self, currents):
        return Coils(self.points, self.tangents, currents)

    def thinned(self, step):
        """Keep every `step`-th sample of each coil."""
        return Coils(self.points[:, ::step], self.tangents[:, ::step], self.currents)


def plasma_surface(nphi=64, ntheta=32, offset=0.0):
    surface = SurfaceRZFourier.from_vmec_input(str(VMEC_INPUT), range="full torus", nphi=nphi, ntheta=ntheta)
    if offset:
        surface.extend_via_normal(offset)
    return surface


def main_coils(path=DATA / "coils.json"):
    """Load the design coils, with currents scaled to a mean field of 1 T on the plasma surface."""
    coils = simsopt.load(str(path)).coils
    points = np.array([c.curve.gamma() for c in coils])
    tangents = np.array([c.curve.gammadash() for c in coils])
    currents = np.array([c.current.get_value() for c in coils])
    b = field(plasma_surface().gamma().reshape(-1, 3), points, tangents, currents)
    return Coils(points, tangents, currents / np.linalg.norm(b, axis=1).mean())


def correction_loops(samples=60):
    """Flat circular loops around the plasma, facing it, each with zero current."""
    nphi, ntheta = LOOP_GRID
    surface = plasma_surface(48, 48, LOOP_OFFSET)
    grid = np.ix_(np.arange(nphi) * 48 // nphi, np.arange(ntheta) * 48 // ntheta)
    centres = surface.gamma()[grid].reshape(-1, 3)
    normals = surface.unitnormal()[grid].reshape(-1, 3)

    u = np.cross(normals, [0.0, 0.0, 1.0])
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    v = np.cross(normals, u)
    angle = 2 * np.pi * np.arange(samples) / samples
    cos, sin = np.cos(angle)[None, :, None], np.sin(angle)[None, :, None]
    points = centres[:, None] + LOOP_RADIUS * (cos * u[:, None] + sin * v[:, None])
    tangents = 2 * np.pi * LOOP_RADIUS * (cos * v[:, None] - sin * u[:, None])
    return Coils(points, tangents, np.zeros(len(centres)))


def reactor_boundary(minor_radius=1.7):
    """Plasma edge of the reference design as a function (theta, phi) -> (R, Z), and its major radius [m]."""
    surface = SurfaceRZFourier.from_vmec_input(str(VMEC_INPUT))
    scale = minor_radius / surface.minor_radius()
    m, n = np.meshgrid(np.arange(surface.mpol + 1), np.arange(-surface.ntor, surface.ntor + 1), indexing="ij")
    rc, zs = scale * surface.rc, scale * surface.zs

    def boundary(theta, phi):
        angle = np.multiply.outer(theta, m) - surface.nfp * np.multiply.outer(phi, n)
        return (np.cos(angle) * rc).sum((-2, -1)), (np.sin(angle) * zs).sum((-2, -1))

    return boundary, scale
