"""Equilibrium of a hot plasma in the field of real coils, including the current that the plasma drives itself.

Most equilibrium codes assume that nested magnetic surfaces exist. Here they are looked for instead, so islands and torn
edges show up. One iteration:

1. Follow field lines in the total field and fit the surfaces in Boozer angles (theta, zeta).
2. Force balance and the bootstrap formula of Redl et al. (2021) give the current density on every surface.
3. Biot-Savart turns the plasma current into a field, which is added to the field of the coils.

All quantities are in SI units. The density is n0 (1 - s^5) and the temperature T0 (1 - s), with s the enclosed flux.
"""
import numba as nb
import numpy as np
from simsopt.mhd.bootstrap import j_dot_B_Redl
from simsopt.mhd.profiles import ProfilePolynomial

from hamming import alphas
from hamming.alphas import BPHI, BR, BZ, EDGE, B

MU0, ELEMENTARY_CHARGE = 4e-7 * np.pi, 1.602177e-19
SOFTENING = 0.2  # smoothing length of the plasma current [m]
FIT_LIMIT = 0.012  # a field line that misses its fitted surface by more than this is in an island [m]
RESONANCE_WIDTH = 0.03  # keeps the pressure-driven current finite where the twist is rational


@nb.njit(parallel=True, fastmath=True, cache=True)
def _smooth_biot_savart(points, active, sources, elements, softening2):
    """Field at the active points; `elements` are current density times volume times mu0 / 4 pi. Arrays are (3, n)."""
    out = np.zeros_like(points)
    for i in nb.prange(points.shape[1]):
        if not active[i]:
            continue
        bx = by = bz = np.float32(0)
        for j in range(sources.shape[1]):
            x = points[0, i] - sources[0, j]
            y = points[1, i] - sources[1, j]
            z = points[2, i] - sources[2, j]
            r2 = x * x + y * y + z * z + softening2
            w = np.float32(1) / (r2 * np.sqrt(r2))
            bx += (elements[1, j] * z - elements[2, j] * y) * w
            by += (elements[2, j] * x - elements[0, j] * z) * w
            bz += (elements[0, j] * y - elements[1, j] * x) * w
        out[0, i], out[1, i], out[2, i] = bx, by, bz
    return out


@nb.njit
def _sample(grid, frame, r, phi, z, channel):
    out, f = np.empty(len(r)), np.empty(8)
    for n in range(len(r)):
        alphas._interpolate(grid, frame, r[n], phi[n], z[n], f)
        out[n] = f[channel]
    return out


class Plasma:
    """Plasma of a given toroidal flux [Wb] in the coil field on the grid of an `AlphaTracer`.

    After `solve`, `grid` holds the total field and `surfaces` one dictionary of Fourier coefficients per surface:
    R (cosine), Z, nu = phi - zeta (sine), |B| and 1 / B^2 (cosine) in the angles m theta - n nfp zeta.
    """

    def __init__(self, tracer, coils, flux, shells=12, turns=60, poloidal=9, central_temperature=12e3):
        nfp = tracer.nfp
        toroidal = {1: 12, 2: 7}.get(nfp, 8)
        self.tracer, self.flux, self.shells, self.turns = tracer, flux, shells, turns
        self.central_temperature, self.pressure0 = central_temperature, 0.0
        self.coil_grid = self.grid = tracer.grid(coils)
        self.plasma_field = np.zeros((*self.grid.shape[:3], 3), np.float32)
        modes = [(m, n) for m in range(poloidal + 1) for n in range(-toroidal, toroidal + 1) if m > 0 or n >= 0]
        self.m, self.n = np.array(modes).T
        self.steps = 2 * len(tracer.phi)  # per turn
        self.rho = (np.arange(shells) + 0.5) / shells  # shells at rho, plus the plasma edge
        self.shell_flux = flux / (2 * np.pi) * np.diff((np.arange(shells + 1) / shells) ** 2)
        self.axis = self.helicity = self.shell_current = None

    # --- one iteration ---------------------------------------------------------------------------------------------

    def _lines(self, r, turns):
        starts = np.stack([np.atleast_1d(r), np.zeros(np.size(r))], 1)
        return alphas._field_lines(self.grid, self.tracer.frame, starts, turns, self.steps)

    def _find_shells(self):
        """Outboard start points of the field lines on all shells and on the edge."""
        frame, per_period = self.tracer.frame, self.steps // self.tracer.nfp
        r, z = self.tracer.boundary0.T
        midplane = r[z * np.roll(z, -1) <= 0]
        axis = self.axis or (midplane.min() + midplane.max()) / 2
        for _ in range(8):  # the magnetic axis is the centre of every surface around it
            p = self._lines(axis, 24)[0, ::per_period]
            low = p[np.abs(p[:, 1]) <= 0.35 * np.nanmax(np.abs(p[:, 1])) + 1e-9, 0]
            axis = (low.min() + low.max()) / 2
        self.axis = axis
        offsets = np.linspace(0.06, 1.12, 26) * (midplane.max() - axis)
        flux = np.full(len(offsets), np.nan)
        for k, line in enumerate(self._lines(axis + offsets, 40)):
            if np.isfinite(line).all():
                p = line[::per_period]
                p = p[np.argsort(np.arctan2(p[:, 1], p[:, 0] - axis))]
                i, j = np.round((p[:, 0] - frame[0]) / frame[2]).astype(int), np.round((p[:, 1] - frame[1]) / frame[2]).astype(int)
                flux[k] = alphas._flux(p[:, 0], p[:, 1]) * np.mean(np.abs(self.grid[0, i, j, BPHI]) * (frame[0] + i * frame[2]))
        closed = np.isfinite(flux) & (np.r_[0, np.diff(np.nan_to_num(flux))] > -0.02 * self.flux)
        self.largest_flux = np.nanmax(flux)
        targets = np.r_[self.rho, 1] ** 2 * self.flux
        return axis + np.interp(targets, np.r_[0, np.maximum.accumulate(flux[closed])], np.r_[0, offsets[closed]])

    def _fit_surface(self, line, axis_line):
        """Boozer angles along one field line, and the surface through it. Returns None if the line leaves the grid."""
        if not np.isfinite(line).all():
            return None
        count, step = len(line), 2 * np.pi / self.steps
        phi = np.arange(count) * step
        r, z, strength = line.T
        rate = strength**2 * r / _sample(self.grid, self.tracer.frame, r, phi, z, BPHI)  # B dl per dphi
        slope = np.gradient(rate)
        action = np.r_[0, np.cumsum(rate[1:] + rate[:-1])] * step / 2 - step * (slope - slope[0]) / 12
        window = np.hanning(count)[1:] ** 2
        covariant = window @ np.diff(action) / (window.sum() * step)  # G + iota I
        zeta = action / covariant
        angle = np.unwrap(np.arctan2(z - axis_line[:, 1], r - axis_line[:, 0]))
        iota = window @ np.diff(angle) / (window @ np.diff(zeta))

        # Refine the twist: |B| must be a function of the symmetry angle alone, up to a small remainder.
        use = np.arange(0, count, 2)
        r, z, strength, phi, zeta = r[use], z[use], strength[use], phi[use], zeta[use]
        helical = 0 if self.helicity is None else self.helicity

        def remainder(trial):
            c = np.cos(np.multiply.outer(zeta, np.arange(7) * (trial - helical)))
            fit = np.linalg.solve(c.T @ c + 1e-7 * count * np.eye(7), c.T @ strength)
            return np.mean((strength - c @ fit) ** 2)

        trials = iota + np.linspace(-3e-3, 3e-3, 25)
        values = np.array([remainder(t) for t in trials])
        k = int(np.argmin(values))
        iota = trials[k]
        if 0 < k < 24:
            iota -= (values[k + 1] - values[k - 1]) / 2 / (values[k + 1] - 2 * values[k] + values[k - 1]) * (trials[1] - trials[0])

        angle = np.multiply.outer(zeta, self.m * iota - self.n * self.tracer.nfp)
        c, s = np.cos(angle), np.sin(angle)
        smooth = np.diag((self.m**2 + (0.7 * self.n) ** 2) ** 2.0) * 5e-10 * count
        constant = np.diag((self.m == 0) & (self.n == 0)) * float(count)
        cosine = np.linalg.solve(c.T @ c + smooth, c.T @ np.stack([r, strength, strength**-2.0], 1)).T
        sine = np.linalg.solve(s.T @ s + smooth + constant, s.T @ np.stack([z, phi - zeta], 1)).T
        error = np.sqrt(np.mean((r - c @ cosine[0]) ** 2 + (z - s @ sine[0]) ** 2))
        return {"iota": iota, "G": covariant, "R": cosine[0], "B": cosine[1], "inverse_b2": cosine[2], "Z": sine[0],
                "nu": sine[1], "error": error}

    def _find_surfaces(self):
        axis_line = self._lines(self.axis, self.turns)[0]
        found = [self._fit_surface(line, axis_line) for line in self._lines(self.starts, self.turns)]
        self.torn = np.array([s is None or not s["error"] < FIT_LIMIT for s in found])
        good, rho = np.flatnonzero(~self.torn), np.r_[self.rho, 1]
        if len(good) < 2:
            raise ValueError("no closed surfaces left")
        for k in np.flatnonzero(self.torn):  # in an island, use the geometry of the neighbours
            i = np.clip(np.searchsorted(good, k), 1, len(good) - 1)
            a, b = good[i - 1], good[i]
            w = (rho[k] - rho[a]) / (rho[b] - rho[a])
            found[k] = {key: found[a][key] * (1 - w) + found[b][key] * w for key in found[a]}
        self.surfaces = found
        if self.helicity is None:  # 0 for quasi-axisymmetric, +-nfp for quasi-helical fields
            strength = np.abs(found[self.shells // 2]["B"])
            self.helicity = self.tracer.nfp * max((-1, 0, 1), key=lambda n: strength[(self.m == 1) & (self.n == n)][0])

    def pressure(self, s):
        """Pressure and its derivative with respect to the enclosed flux s."""
        return self.pressure0 * (1 - s) * (1 - s**5), -self.pressure0 * (1 - s**5 + 5 * s**4 * (1 - s))

    def _bootstrap(self, cos):
        """Toroidal current inside each shell, times mu0 / 2 pi. It always strengthens the twist it feeds on."""
        s, shells = self.rho**2, self.surfaces[: self.shells]
        iota, g = np.array([x["iota"] for x in shells]) - self.helicity, np.array([x["G"] for x in shells])
        inverse_b2 = np.array([x["inverse_b2"][0] for x in shells])
        trapped, epsilon, inverse_b = [], [], []
        for x in shells:
            b = np.maximum(cos @ x["inverse_b2"], 1e-4) ** -0.5
            w = b**-2 / np.mean(b**-2)
            slope = np.linspace(0, 1, 200) / b.max()
            passing = np.array([np.mean(np.sqrt(np.maximum(1 - v * b, 0)) * w) for v in slope])
            trapped.append(1 - 0.75 * np.trapezoid(slope / passing, slope) / np.mean(b**-2))
            epsilon.append((b.max() - b.min()) / (b.max() + b.min()))
            inverse_b.append(np.mean(w / b))
        density = self.pressure0 / (2 * self.central_temperature * ELEMENTARY_CHARGE)
        temperature = ProfilePolynomial([self.central_temperature, -self.central_temperature])
        parallel = j_dot_B_Redl(ProfilePolynomial([density, 0, 0, 0, 0, -density]), temperature, temperature, 1.0, 0, s, np.abs(g),
                                np.abs(g) * np.array(inverse_b), np.abs(iota), np.array(epsilon), np.array(trapped),
                                -self.flux / (2 * np.pi), self.tracer.nfp)[0]
        current = MU0 * np.abs(parallel) * inverse_b2 * self.shell_flux * np.sign(iota * g)
        enclosed = np.cumsum(current) - current / 2
        current = current - MU0 * self.pressure(s)[1] / (self.flux / (2 * np.pi)) * inverse_b2 * enclosed * self.shell_flux
        return current if self.shell_current is None else (current + self.shell_current) / 2

    def _currents(self, bootstrap, n_theta=54):
        """Positions and elements of the plasma current for the Biot-Savart law."""
        nfp, m, n = self.tracer.nfp, self.m, self.n * self.tracer.nfp
        n_zeta = 100 // nfp * nfp
        theta, zeta = 2 * np.pi * np.arange(n_theta) / n_theta, 2 * np.pi * np.arange(n_zeta) / n_zeta
        angle = np.multiply.outer(theta, m)[:, None] - np.multiply.outer(zeta, n)[None]
        cos, sin = np.cos(angle), np.sin(angle)
        self.shell_current = self._bootstrap(cos[:, : n_zeta // nfp]) if bootstrap else np.zeros(self.shells)
        gradient = self.pressure(self.rho**2)[1] / (self.flux / (2 * np.pi))

        sources, elements = [], []
        for k, x in enumerate(self.surfaces[: self.shells]):
            # psi decreases outwards if the field points along phi, so that (psi, theta, zeta) is right-handed.
            sense = np.sign(x["G"])
            d_current, d_pressure = -sense * self.shell_current[k] / self.shell_flux[k], -sense * gradient[k]
            jacobian = x["G"] * x["inverse_b2"]
            d_g = -MU0 * d_pressure * jacobian[0] - x["iota"] * d_current
            detuning = x["iota"] * m - n
            radial = MU0 * d_pressure * jacobian * detuning / (detuning**2 + RESONANCE_WIDTH**2)
            radial[(m == 0) & (n == 0)] = 0
            j_zeta, j_theta = d_current - cos @ (radial * m), -cos @ (radial * n) - d_g

            r, phi = cos @ x["R"], zeta + sin @ x["nu"]
            r_theta, z_theta, phi_theta = -sin @ (x["R"] * m), cos @ (x["Z"] * m), cos @ (x["nu"] * m)
            r_zeta, z_zeta, phi_zeta = sin @ (x["R"] * n), -cos @ (x["Z"] * n), 1 - cos @ (x["nu"] * n)
            j_r, j_z = j_theta * r_theta + j_zeta * r_zeta, j_theta * z_theta + j_zeta * z_zeta
            j_phi = r * (j_theta * phi_theta + j_zeta * phi_zeta)
            weight = sense * self.shell_flux[k] * (2 * np.pi / n_theta) * (2 * np.pi / n_zeta) / (4 * np.pi)
            c, s = np.cos(phi), np.sin(phi)
            sources.append(np.stack([r * c, r * s, sin @ x["Z"]]).reshape(3, -1))
            elements.append(weight * np.stack([j_r * c - j_phi * s, j_r * s + j_phi * c, j_z]).reshape(3, -1))
        return tuple(np.ascontiguousarray(np.concatenate(x, 1).astype(np.float32)) for x in (sources, elements))

    def _field_of(self, sources, elements):
        """Cylindrical components of the plasma field on the grid, using stellarator symmetry."""
        tracer, shape = self.tracer, self.grid.shape[:3]
        planes = shape[0] // tracer.nfp
        half = planes // 2 + 1
        nodes = np.ascontiguousarray(tracer.nodes.reshape(3, *shape)[:, :half].reshape(3, -1))
        active = tracer.active[:half].ravel()
        bx, by, bz = _smooth_biot_savart(nodes, active, sources, elements, np.float32(SOFTENING**2)).reshape(3, half, *shape[1:])
        c, s = np.cos(tracer.phi[:half])[:, None, None], np.sin(tracer.phi[:half])[:, None, None]
        out = np.zeros((planes, *shape[1:], 3), np.float32)
        out[:half] = np.stack([bx * c + by * s, by * c - bx * s, bz], -1)
        mirrored = np.arange(1, planes - half + 1)
        out[planes - mirrored] = out[mirrored][:, :, ::-1] * np.array([-1, 1, 1], np.float32)
        return np.tile(out, (tracer.nfp, 1, 1, 1))

    def total(self, coil_grid):
        """Add the plasma field to the field of any build of the coils."""
        grid = coil_grid.copy()
        grid[..., [BR, BPHI, BZ]] += self.plasma_field
        grid[..., B] = np.sqrt((grid[..., [BR, BPHI, BZ]] ** 2).sum(-1))
        return self.tracer.add_gradient(grid)

    # --- public ----------------------------------------------------------------------------------------------------

    def solve(self, pressure, iterations=10, ramp=6, relaxation=0.6, bootstrap=True, log=None):
        """Raise the central pressure [Pa] over `ramp` iterations and iterate to self-consistency."""
        start = self.pressure0
        for k in range(iterations + 1):
            self.pressure0 = start + (pressure - start) * min(1, (k + 1) / ramp)
            self.starts = self._find_shells()
            self._find_surfaces()
            if log:
                log(self.summary())
            if k < iterations:
                new = self._field_of(*self._currents(bootstrap))
                self.change = np.abs(new - self.plasma_field)[self.coil_grid[..., EDGE] < 0].mean()
                self.plasma_field = (1 - relaxation) * self.plasma_field + relaxation * new
                self.grid = self.total(self.coil_grid)
        return self

    def inherit(self, previous):
        """Start from the plasma of slightly different coils."""
        for name in ("pressure0", "axis", "helicity", "shell_current", "surfaces"):
            setattr(self, name, getattr(previous, name))
        self.plasma_field = self._field_of(*self._currents(bootstrap=True))
        self.grid = self.total(self.coil_grid)
        return self

    def edge(self, poloidal=10, toroidal=10):
        """Plasma edge as rows (m, n, R, Z) in the ordinary toroidal angle, as in the design files."""
        x, nfp, size = self.surfaces[-1], self.tracer.nfp, 64
        theta, phi = (2 * np.pi * v.ravel() / size for v in np.meshgrid(np.arange(size), np.arange(size) / nfp, indexing="ij"))
        zeta = phi
        for _ in range(12):  # phi = zeta + nu(theta, zeta)
            zeta = phi - np.sin(np.multiply.outer(theta, self.m) - nfp * np.multiply.outer(zeta, self.n)) @ x["nu"]
        angle = np.multiply.outer(theta, self.m) - nfp * np.multiply.outer(zeta, self.n)
        modes = np.array([(m, n) for m in range(poloidal + 1) for n in range(-toroidal, toroidal + 1) if m > 0 or n >= 0])
        fit = np.multiply.outer(theta, modes[:, 0]) - nfp * np.multiply.outer(phi, modes[:, 1])
        r = np.linalg.lstsq(np.cos(fit), np.cos(angle) @ x["R"], rcond=1e-10)[0]
        z = np.linalg.lstsq(np.sin(fit), np.sin(angle) @ x["Z"], rcond=1e-10)[0]
        return [[int(m), int(n), round(a, 5), round(b, 5)] for (m, n), a, b in zip(modes, r.tolist(), z.tolist())
                if abs(a) + abs(b) > 1e-4]

    @property
    def current(self):
        """Total toroidal plasma current [A]."""
        return abs(self.shell_current.sum()) * 2 * np.pi / MU0

    @property
    def beta(self):
        """Mean pressure relative to the mean magnetic pressure."""
        shells = self.surfaces[: self.shells]
        inverse_b2 = np.array([x["inverse_b2"][0] for x in shells])
        volume = np.abs([x["G"] for x in shells]) * inverse_b2 * self.rho
        return 2 * MU0 * (self.pressure(self.rho**2)[0] * volume).sum() / (volume / inverse_b2).sum()

    @property
    def iota(self):
        """Twist on every shell and at the edge."""
        return np.abs([x["iota"] for x in self.surfaces])

    @property
    def symmetry_error(self):
        """Part of |B| that breaks the symmetry, relative to its mean, on every shell and at the edge."""
        off = self.n * self.tracer.nfp != self.helicity * self.m
        return np.array([np.sqrt((x["B"][off] ** 2).sum() / 2) / x["B"][0] for x in self.surfaces])

    @property
    def well(self):
        """Relative drop of the volume per flux from the second shell to the edge. Positive values are stabilising."""
        v = [abs(x["G"]) * x["inverse_b2"][0] for x in (self.surfaces[1], self.surfaces[-1])]
        return 1 - v[1] / v[0]

    def summary(self):
        current = 0 if self.shell_current is None else self.current
        return (f"beta {100 * self.beta:.2f} %, current {current / 1e6:.2f} MA, twist {self.iota[0]:.3f} to {self.iota[-1]:.3f}, "
                f"symmetry error {100 * self.symmetry_error[1]:.2f} to {100 * self.symmetry_error[-1]:.2f} %, well {100 * self.well:+.1f} %, "
                f"torn shells {self.torn.sum()} of {len(self.torn)}, closed flux {self.largest_flux / self.flux:.2f}")
