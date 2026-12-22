"""Quasisymmetry error of a vacuum field, measured along field lines.

On a vacuum flux surface the Boozer toroidal angle is proportional to chi, the integral of B along the line. The
spectrum of |B| against chi therefore gives the Boozer amplitudes directly. In a quasi-axisymmetric field every
toroidal mode n != 0 breaks the symmetry.
"""
import jax
import jax.numpy as jnp
import numpy as np
from scipy.optimize import minimize_scalar

from hamming.field import field_per_ampere_at
from hamming.geometry import plasma_surface

TURNS = 60
STEPS_PER_TURN = 64
MODES = [(m, n) for m in range(5) for n in range(-20, 21) if m > 0 or n >= 0]
_N = np.array([n for _, n in MODES])
SYMMETRY_BREAKING = _N != 0
LONG_WAVE = SYMMETRY_BREAKING & (abs(_N) <= 10)  # excludes the ripple of the 16 single coils

_EDGE = plasma_surface(8, 64).gamma()[0][:, 0].max()
# Major radius where each traced line starts, at phi = 0 and Z = 0.
FITTED_SURFACES = np.array([1.17, 1.22, _EDGE - 0.03])  # the correction sees these
HELD_OUT_SURFACES = np.array([1.185, 1.245, _EDGE - 0.012])  # the correction never sees these


@jax.jit
def _trace(points, tangents, currents, start_radii):
    """Follow field lines with RK4 in the toroidal angle; return chi and |B| at every step."""
    h = 2 * jnp.pi / STEPS_PER_TURN

    def rhs(state, phi):
        r, z = state[:, 0], state[:, 1]
        cos, sin = jnp.cos(phi), jnp.sin(phi)
        at = jnp.stack([r * cos, r * sin, z], 1)
        b = jax.vmap(lambda p: currents @ field_per_ampere_at(p, points, tangents))(at)
        b_r, b_phi = b[:, 0] * cos + b[:, 1] * sin, b[:, 1] * cos - b[:, 0] * sin
        b2 = (b**2).sum(1)
        return jnp.stack([r * b_r / b_phi, r * b[:, 2] / b_phi, r * b2 / b_phi], 1), jnp.sqrt(b2)

    def step(state, k):
        phi = k * h
        k1, strength = rhs(state, phi)
        k2, _ = rhs(state + h / 2 * k1, phi + h / 2)
        k3, _ = rhs(state + h / 2 * k2, phi + h / 2)
        k4, _ = rhs(state + h * k3, phi + h)
        return state + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4), (state[:, 2], strength)

    start = jnp.stack([start_radii, 0 * start_radii, 0 * start_radii], 1)
    return jax.lax.scan(step, start, jnp.arange(STEPS_PER_TURN * TURNS))[1]


def boozer_amplitudes(coils, surfaces=FITTED_SURFACES):
    """Cosine and sine amplitudes of |B| / mean |B|, shape (surface, mode, 2)."""
    chi, strength = map(np.asarray, _trace(*map(jnp.asarray, (*coils.parts(), surfaces))))
    return np.array([_fit_modes(chi[:, j], strength[:, j]) for j in range(len(surfaces))])


def _fit_modes(chi, strength):
    phi = np.abs(chi) * 2 * np.pi * TURNS / abs(chi[-1]) * (1 - 1 / len(chi))
    window = np.hanning(len(chi))
    signal = (strength - strength.mean()) * window

    # The rotational transform is the frequency of the strongest mode, (m, n) = (1, 0).
    def negative_power(iota):
        return -abs(np.exp(-1j * iota * phi) @ signal)

    grid = np.linspace(0.36, 0.48, 241)
    coarse = grid[np.argmin([negative_power(i) for i in grid])]
    iota = minimize_scalar(negative_power, bounds=(coarse - 5e-4, coarse + 5e-4), method="bounded",
                           options={"xatol": 1e-7}).x

    phase = np.array([m * iota - n for m, n in MODES])[:, None] * phi
    basis = np.concatenate([np.cos(phase), np.sin(phase)]).T * window[:, None]
    normal_matrix = basis.T @ basis + 1e-9 * len(chi) * np.eye(basis.shape[1])
    amplitudes = np.linalg.solve(normal_matrix, basis.T @ (strength * window))
    return amplitudes.reshape(2, -1).T / strength.mean()


def symmetry_error(amplitudes, modes=LONG_WAVE):
    """Root-mean-square of the given modes relative to mean |B|, on the worst surface."""
    return np.sqrt((amplitudes[:, modes] ** 2).sum((1, 2)) / 2).max()
