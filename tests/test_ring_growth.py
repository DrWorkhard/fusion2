import numpy as np

from hamming import ring_growth
from hamming.ring_design import RING, balance


def test_matrix_is_the_linearisation_of_the_full_equations(monkeypatch):
    """Ideal fluid theory, written down a second time in angles and disturbed a little both ways, changes as the matrix says."""
    for name in ("GRAIN", "STICKY", "DRAG"):
        monkeypatch.setattr(ring_growth, name, 0)
    waves, points, table = 3, 16, balance(RING, 56)
    r, z = np.meshgrid(table["r"], table["z"], indexing="ij")
    turns, angles = np.fft.fftfreq(points, 1 / points)[:, None, None], np.arange(points)[:, None, None] * 2 * np.pi / points
    a = np.random.default_rng(1).normal(size=(2, 3, 8, 1, 1))
    wave = np.exp(-((r - 0.62) ** 2 + (z - 0.05) ** 2) / 0.18 ** 2) * ((a[0] + 1j * a[1]) * np.array([1, 5, 5])[:, None, None, None] * np.stack([0 * r + 1, r - 0.6, z])[:, None]).sum(0)
    wave[3:6] *= 0.1        # the vector potential

    def slope_of(f, h, axis):       # fourth order; wrong only at the walls, where the wave is zero
        return (8 * (np.roll(f, -1, axis) - np.roll(f, 1, axis)) - np.roll(f, -2, axis) + np.roll(f, 2, axis)) / 12 / h

    def d_r(f):
        return slope_of(f, table["h"], -2)

    def d_z(f):
        return slope_of(f, table["hz"], -1)

    def around(f):
        return np.fft.ifft(1j * turns * np.fft.fft(f, axis=0), axis=0).real / r

    def curl(f):
        return np.array([around(f[2]) - d_z(f[1]), d_z(f[0]) - d_r(f[2]), d_r(r * f[1]) / r - around(f[0])])

    def cross(f, g):
        return np.array([f[1] * g[2] - f[2] * g[1], f[2] * g[0] - f[0] * g[2], f[0] * g[1] - f[1] * g[0]])

    def change(size):
        x = size * (wave[:, None] * np.exp(1j * waves * angles)).real
        still = np.array([np.broadcast_to(table[k], x[0].shape) for k in ("radial", "toroidal", "axial")])
        v, b, p, density = x[:3] + np.stack([0 * r, table["speed"], 0 * r])[:, None], still + curl(x[3:6]), x[6] + table["pressure"], x[7] + table["density"]

        def carried(f):
            return v[0] * d_r(f) + v[1] * around(f) + v[2] * d_z(f)
        swelling = d_r(r * v[0]) / r + around(v[1]) + d_z(v[2])
        push = (cross(curl(curl(x[3:6])) + curl(still), b) - np.array([d_r(p), around(p), d_z(p)])) / density
        return np.array([push[0] - carried(v[0]) + v[1] ** 2 / r, push[1] - carried(v[1]) - v[0] * v[1] / r, push[2] - carried(v[2]), *cross(v, b),
                         -carried(p) - ring_growth.GAMMA * p * swelling, -carried(density) - density * swelling])
    slope = 2 * ((change(1e-5) - change(-1e-5)) / 2e-5 * np.exp(-1j * waves * angles)).mean(1)
    guess = (ring_growth.matrix(table, waves, 0, 0, 0) @ wave.ravel()).reshape(slope.shape)
    inside = table["depth"] > 0.3
    error = [np.linalg.norm((g - s)[inside]) / np.linalg.norm(s[inside]) for g, s in zip(guess, slope)]
    assert max(error) < 0.01
