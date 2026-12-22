"""Second, independent way to compute the symmetry error: simsopt's BoozerSurface instead of field-line tracing."""
import numpy as np
from simsopt.field import BiotSavart, Coil, Current
from simsopt.geo import BoozerSurface, CurveXYZFourier, SurfaceRZFourier, SurfaceXYZTensorFourier, Volume

from hamming.field import MU0
from hamming.geometry import DATA

WOUT = DATA / "wout_LandremanPaul2021_QA_lowres.nc"
RESOLUTION = {"mpol": 4, "ntor": 10, "stellsym": False, "nfp": 1}
CONSTRAINT_WEIGHT = 100.0


def _fourier_curve(points, order):
    coefficients = np.fft.rfft(points, axis=0) / len(points)
    dofs = []
    for axis in range(3):
        dofs.append(coefficients[0, axis].real)
        for k in range(1, order + 1):
            dofs += [-2 * coefficients[k, axis].imag, 2 * coefficients[k, axis].real]
    curve = CurveXYZFourier(max(24, 4 * order), order)
    curve.x = np.array(dofs)
    return curve


def boozer_symmetry_error(main, loops=None, max_mode=10):
    """Long-wave symmetry error on the surface at half the toroidal flux.

    `main` and `loops` are `Coils`; use full resolution for `main`. This is one surface, so compare it with a
    traced surface near mid-radius or treat it as a cross-check to about 10 %.
    """
    filaments = [Coil(_fourier_curve(p, 30), Current(i)) for p, i in zip(main.points, main.currents)]
    if loops is not None:
        filaments += [Coil(_fourier_curve(p, 1), Current(i)) for p, i in zip(loops.points, loops.currents)]
    field = BiotSavart(filaments)

    grid = {"quadpoints_phi": np.linspace(0, 1, 36, endpoint=False),
            "quadpoints_theta": np.linspace(0, 1, 14, endpoint=False)}
    surface = SurfaceXYZTensorFourier(**RESOLUTION, **grid)
    surface.least_squares_fit(SurfaceRZFourier.from_wout(str(WOUT), s=0.5, **grid).gamma())
    field.set_points(surface.gamma().reshape(-1, 3))
    direction = np.sign((field.B().reshape(surface.gamma().shape) * surface.gammadash1()).sum())
    volume = Volume(surface)
    solver = BoozerSurface(field, surface, volume, volume.J(), constraint_weight=CONSTRAINT_WEIGHT)
    solver.minimize_boozer_penalty_constraints_ls(
        tol=1e-9, maxiter=12, constraint_weight=CONSTRAINT_WEIGHT, iota=0.42,
        G=direction * MU0 * np.abs(main.currents).sum(), method="manual")

    nphi, ntheta = 80, 32
    fine = SurfaceXYZTensorFourier(**RESOLUTION, quadpoints_phi=np.linspace(0, 1, nphi, endpoint=False),
                                   quadpoints_theta=np.linspace(0, 1, ntheta, endpoint=False))
    fine.x = surface.x
    field.set_points(fine.gamma().reshape(-1, 3))
    strength = np.linalg.norm(field.B(), axis=1).reshape(nphi, ntheta)
    power = np.abs(np.fft.fft2(strength / strength.mean()) / strength.size) ** 2
    n = np.abs(np.fft.fftfreq(nphi, 1 / nphi))
    return np.sqrt(power[(n > 0) & (n <= max_mode)].sum())
