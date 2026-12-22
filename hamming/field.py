"""Biot-Savart field of closed filaments."""
import jax
import jax.numpy as jnp
import numpy as np

jax.config.update("jax_enable_x64", True)
MU0 = 4e-7 * np.pi


def field_per_ampere_at(point, points, tangents):
    """Field at one point for unit current in each coil, shape (coil, 3)."""
    d = point - points
    r3 = (d**2).sum(-1) ** 1.5
    return MU0 / (4 * jnp.pi) * (jnp.cross(tangents, d) / r3[..., None]).mean(1)


@jax.jit
def _field_per_ampere(at, points, tangents):
    return jax.lax.map(lambda p: field_per_ampere_at(p, points, tangents), at, batch_size=64)


def field_per_ampere(at, points, tangents):
    """Field at each of the `at` points for unit current in each coil, shape (point, coil, 3)."""
    return np.asarray(_field_per_ampere(*map(jnp.asarray, (at, points, tangents))))


def field(at, points, tangents, currents):
    """Total field, shape (point, 3)."""
    return np.einsum("pck,c->pk", field_per_ampere(at, points, tangents), currents)
