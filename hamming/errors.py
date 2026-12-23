"""Random manufacturing errors, and the alignment of the coils that follows assembly."""
import numpy as np
from scipy.spatial.transform import Rotation

from hamming.field import field, field_per_ampere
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


def move(coils, moves):
    """Shift every coil (columns 0 to 2) and turn it by a rotation vector (3 to 5), as a length at its rms radius."""
    points, tangents = coils.points.copy(), coils.tangents.copy()
    for k, x in enumerate(moves):
        centre = points[k].mean(0)
        arm = points[k] - centre
        rotation = Rotation.from_rotvec(x[3:] / np.sqrt((arm**2).sum(1).mean()))
        points[k] = centre + x[:3] + rotation.apply(arm)
        tangents[k] = rotation.apply(tangents[k])
    return Coils(points, tangents, coils.currents)


def realign(built, design, at, iterations=2, step=1e-3, current_unit=0.01, regularisation=5e-3):
    """Move every built coil rigidly and trim its current so that the field at the points `at` matches the design.

    The shapes of the built coils count as exactly measured. Known since Wechsung et al. (2022). A current change of 1 %
    costs as much as a move of 1 m. Returns the coils and the moves.
    """
    n, target = len(built.points), field(at, *design.parts())
    x = np.zeros((7, n))  # one row per kind of move, currents last

    def fields(moves, trims):
        moved = move(built, moves.T)
        per_ampere = field_per_ampere(at, moved.points, moved.tangents)
        return np.moveaxis(per_ampere, 1, 2).reshape(-1, n) * built.currents * (1 + current_unit * trims)

    for _ in range(iterations):
        now, columns = fields(x[:6], x[6]), []
        for j in range(6):
            shifted = x[:6].copy()
            shifted[j] += step
            columns.append((fields(shifted, x[6]) - now) / step)
        a = np.concatenate([*columns, now * current_unit], 1) / np.sqrt(target.size)
        error = (now.sum(1) - target.ravel()) / np.sqrt(target.size)
        hessian = a.T @ a + regularisation**2 * np.eye(7 * n)
        x -= np.linalg.solve(hessian, a.T @ error + regularisation**2 * x.ravel()).reshape(7, n)
    return move(built, x[:6].T).with_currents(built.currents * (1 + current_unit * x[6])), x[:6].T
