"""Corrections applied after assembly.

`Correction` holds the settings that stay adjustable in operation: relative changes of the 16 main-coil currents and
the 96 loop currents, the latter as a fraction of the mean main-coil current.
"""
import numpy as np
from scipy.optimize import lsq_linear
from scipy.spatial.transform import Rotation

from hamming.field import field_per_ampere
from hamming.geometry import DATA, Coils, correction_loops, main_coils, plasma_surface
from hamming.symmetry import LONG_WAVE, boozer_amplitudes

MAIN_LIMIT = 0.01
LOOP_LIMIT = 0.02
MODE_NOISE = 2e-5  # measurement error per mode amplitude, relative to mean |B|
PROBE_NOISE = 3e-4  # measurement error of the normal field per probe, relative to mean |B|


class Corrector:
    def __init__(self, design=None):
        self.design = design or main_coils()
        self.loops = correction_loops()
        self.n_main = len(self.design.currents)
        self.n_loops = len(self.loops.currents)
        self.loop_unit = np.abs(self.design.currents).mean()

        surface = plasma_surface()
        normals = surface.normal().reshape(-1, 3)
        areas = np.linalg.norm(normals, axis=1)
        self.probes = surface.gamma().reshape(-1, 3)
        self.probe_normals = normals / areas[:, None]
        self.probe_weights = np.sqrt(areas / areas.sum())

    def apply(self, coils, settings):
        """Coils for the field-line tracer, including the loops, with the given settings."""
        main, loops = np.split(settings, [self.n_main])
        return coils.with_currents(coils.currents * (1 + main)).thinned(2) + self.loops.with_currents(
            loops * self.loop_unit)

    def amplitudes(self, coils, settings=None, **kwargs):
        settings = np.zeros(self.n_main + self.n_loops) if settings is None else settings
        return boozer_amplitudes(self.apply(coils, settings), **kwargs)

    # Aimed correction: repair only the long-wave modes that break the symmetry.

    def response_column(self, index):
        """Change of the harmful modes per unit change of one setting, for the perfect design."""
        step = np.zeros(self.n_main + self.n_loops)
        step[index] = 1e-3 if index < self.n_main else 3e-3
        plus, minus = (self.amplitudes(self.design, sign * step)[:, LONG_WAVE].ravel() for sign in (1, -1))
        return (plus - minus) / (2 * step[index])

    def aimed(self, coils, rng, response=None, mode_noise=MODE_NOISE, iterations=3):
        """Measure the harmful modes and solve a bounded least-squares problem for the settings."""
        response = np.load(DATA / "response_matrix.npy") if response is None else response
        limits = np.repeat([MAIN_LIMIT, LOOP_LIMIT], [self.n_main, self.n_loops])
        settings = np.zeros(len(limits))
        matrix = np.vstack([response * limits, 1e-5 * np.eye(len(limits))])
        for _ in range(iterations):
            measured = self.amplitudes(coils, settings)[:, LONG_WAVE].ravel()
            measured = measured + mode_noise * rng.standard_normal(measured.shape)
            target = np.concatenate([response @ settings - measured, np.zeros(len(limits))])
            settings = lsq_linear(matrix, target, bounds=(-1, 1)).x * limits
        return settings

    # Conventional correction: cancel the field component normal to the plasma surface.

    def _normal_field(self, coils):
        """Normal field per ampere at the probes, shape (probe, coil)."""
        return np.einsum("pck,pk->pc", field_per_ampere(self.probes, coils.points, coils.tangents),
                         self.probe_normals)

    def _measure_normal_field(self, coils, settings, rng):
        applied = self.apply(coils, settings)
        exact = self._normal_field(coils) @ applied.currents[: self.n_main]
        exact += self._normal_field(self.loops) @ applied.currents[self.n_main:]
        return exact + PROBE_NOISE * np.sqrt(len(exact) / 1024) * rng.standard_normal(len(exact))

    def _cancel(self, jacobian, scale, measured):
        """Tikhonov-regularised weighted least squares, with the unknowns scaled by their expected size."""
        u, s, vt = np.linalg.svd(self.probe_weights[:, None] * jacobian * scale, full_matrices=False)
        damping = 0.3 * max(1e-4, PROBE_NOISE / 32)
        return -scale * (vt.T @ (s / (s**2 + damping**2) * (u.T @ (self.probe_weights * measured))))

    def conventional(self, coils, rng, iterations=2):
        """Choose the settings from normal-field measurements. Loop currents are not limited here."""
        settings = np.zeros(self.n_main + self.n_loops)
        jacobian = np.hstack([self._normal_field(self.design) * self.design.currents,
                              self._normal_field(self.loops) * self.loop_unit])
        scale = np.repeat([3e-3, 3e-2], [self.n_main, self.n_loops])
        for _ in range(iterations):
            settings = settings + self._cancel(jacobian, scale, self._measure_normal_field(coils, settings, rng))
        return settings

    def field_guided_alignment(self, coils, rng, iterations=2):
        """Move the main coils rigidly and trim their currents, guided by normal-field measurements."""
        no_loops = np.zeros(self.n_main + self.n_loops)
        base, h = self._normal_field(self.design), 1e-4
        columns = []
        for dof in range(6):
            moves = np.zeros((self.n_main, 6))
            moves[:, dof] = h
            columns.append((self._normal_field(move(self.design, moves)) - base) * self.design.currents / h)
        jacobian = np.hstack([np.stack(columns, 2).reshape(len(base), -1), base * self.design.currents])
        scale = np.full(jacobian.shape[1], 3e-3)
        for _ in range(iterations):
            step = self._cancel(jacobian, scale, self._measure_normal_field(coils, no_loops, rng))
            coils = move(coils, step[: 6 * self.n_main].reshape(-1, 6))
            coils = coils.with_currents(coils.currents * (1 + step[6 * self.n_main:]))
        return coils


def move(coils, moves):
    """Shift each coil by moves[:, :3] and rotate it about its centre by the rotation vector moves[:, 3:]."""
    rotation = Rotation.from_rotvec(moves[:, 3:]).as_matrix()
    centre = coils.points.mean(1, keepdims=True)
    points = np.einsum("cqk,cjk->cqj", coils.points - centre, rotation) + centre + moves[:, None, :3]
    return Coils(points, np.einsum("cqk,cjk->cqj", coils.tangents, rotation), coils.currents)
