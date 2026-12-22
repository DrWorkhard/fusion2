"""Random manufacturing errors and the survey that follows assembly."""
import numpy as np

from hamming.geometry import Coils


def imprecise_build(design, sigma, correlation_length, seed):
    """Deform every coil smoothly and independently, following Wechsung et al. (2022).

    `sigma` is the standard deviation per axis in units of R. `correlation_length` is a fraction of the coil's
    circumference: short lengths bend a coil, long lengths mostly shift and tilt it.
    """
    n = design.points.shape[1]
    lag = (np.arange(n)[:, None] - np.arange(n)[None]) / n
    images = np.arange(-5, 6)
    covariance = sum(np.exp(-((lag + i) / correlation_length) ** 2) for i in images)
    covariance /= np.exp(-((images / correlation_length) ** 2)).sum()
    factor = np.linalg.cholesky(covariance + 1e-9 * np.eye(n))

    noise = np.random.default_rng(seed).standard_normal(design.points.shape)
    shift = sigma * np.einsum("qp,cpk->cqk", factor, noise)
    wavenumber = np.fft.fftfreq(n, 1 / n)[None, :, None]
    slope = np.fft.ifft(2j * np.pi * wavenumber * np.fft.fft(shift, axis=1), axis=1).real
    return Coils(design.points + shift, design.tangents + slope, design.currents)


def survey(built, design):
    """Move every built coil rigidly to its best fit with the design shape (Kabsch algorithm)."""
    points, tangents = built.points.copy(), built.tangents.copy()
    for c in range(len(points)):
        target_centre = design.points[c].mean(0)
        a = built.points[c] - built.points[c].mean(0)
        u, _, vt = np.linalg.svd(a.T @ (design.points[c] - target_centre))
        rotation = u @ np.diag([1, 1, np.sign(np.linalg.det(u @ vt))]) @ vt
        points[c] = a @ rotation + target_centre
        tangents[c] = built.tangents[c] @ rotation
    return Coils(points, tangents, built.currents)
