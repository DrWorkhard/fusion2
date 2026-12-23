import jax.numpy as jnp
import numpy as np

from hamming.coil_design import CONDUCTOR_RADIUS, LINES, SURFACES, UNIT, CoilDesign, self_field
from hamming.designs import read_design


def test_hoop_force_of_a_ring():
    radius, u = 4.0, 2 * np.pi * np.arange(64) / 64
    ring = radius * np.stack([np.cos(u), np.sin(u), 0 * u], 1)
    tangent = 2 * np.pi * radius * np.stack([-np.sin(u), np.cos(u), 0 * u], 1)
    field = np.asarray(self_field(jnp.array(ring), jnp.array(tangent), jnp.array(-((2 * np.pi) ** 2) * ring)))
    exact = 1e-7 / radius * (np.log(8 * radius / CONDUCTOR_RADIUS) - 0.75)
    np.testing.assert_allclose(field[:, 2], exact, rtol=2e-3)


def test_derivatives_match_finite_differences():
    design = read_design("hot8")
    coils = CoilDesign(design["nfp"], design["coils"], design["currents"], turns=2, steps=24, samples=32)
    rng = np.random.default_rng(0)
    starts = [5.62, 6.16, 6.84, 7.39, 7.84, 8.2]  # near the axis and the surfaces of the hot plasma
    x = np.r_[coils.x, starts, np.full(LINES - 1, 0.6 * UNIT)]
    plasma = {"field": 0.01 * rng.standard_normal((6, 8, 8, 3)), "frame": np.array([3.0, -5.0, 1.5]),
              "trust": np.ones(5), "size_from": np.eye(5)[-1], "spacing": np.sqrt(SURFACES[:-1]), "flux": np.ones(5)}
    direction = rng.standard_normal(len(x)) * 1e-6
    exact = np.asarray(coils._jacobian(x, plasma)) @ direction
    ahead, behind = (np.asarray(coils._residual(x + s * direction, plasma)) for s in (1, -1))
    np.testing.assert_allclose(exact, (ahead - behind) / 2, atol=1e-4 * np.abs(exact).max())
