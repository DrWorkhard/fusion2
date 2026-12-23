"""Coil optimisation for a hot plasma, without an intermediate plasma shape.

The unknowns are the coils. Six field lines (the magnetic axis and five surfaces) are followed in the field of the coils
plus the frozen field of the plasma current. They give symmetry, twist, magnetic well and size of the plasma, and a
Gauss-Newton method improves them within engineering limits. Alternate with `Plasma.solve`, see
`scripts/design_coils.py`. All quantities are in SI units.
"""
from dataclasses import dataclass

import jax
import jax.numpy as jnp
import numpy as np

jax.config.update("jax_enable_x64", True)

SURFACES = np.array([0.05, 0.25, 0.5, 0.75, 1.0])  # enclosed flux of the field lines, relative to the plasma edge
LINES = len(SURFACES) + 1
MODES = 7  # poloidal modes of |B| and of the cross-sections
CONDUCTOR_RADIUS = 0.4  # of the round conductor in the force calculation [m]
UNIT = 10.0  # currents and twists are scaled so that a step of 1 is large for every unknown


@dataclass
class Limits:
    """What the coils must respect. Lengths in m, force in MN/m, curvature in 1/m."""

    twist: tuple = (0.48, 0.645)
    well: float = 0.02
    coil_length: float = 515.0
    force: float = 200.0
    plasma_distance: float = 1.6
    coil_distance: float = 0.8
    curvature: float = 0.8
    field: float = 5.7  # on the magnetic axis [T]


def _excess(value):
    return jnp.maximum(value, 0.0).ravel()


def _biot_savart(points, sources, elements):
    d = points[:, None] - sources[None]
    r2 = (d**2).sum(-1)
    w = 1 / (r2 * jnp.sqrt(r2))
    e = elements
    return jnp.stack([((e[:, 1] * d[..., 2] - e[:, 2] * d[..., 1]) * w).sum(1),
                      ((e[:, 2] * d[..., 0] - e[:, 0] * d[..., 2]) * w).sum(1),
                      ((e[:, 0] * d[..., 1] - e[:, 1] * d[..., 0]) * w).sum(1)], -1)


def _cross_matrix(v):
    """Matrices M with M w = v x w for vectors v of shape (..., 3)."""
    zero = jnp.zeros_like(v[..., 0])
    return jnp.stack([jnp.stack([zero, -v[..., 2], v[..., 1]], -1), jnp.stack([v[..., 2], zero, -v[..., 0]], -1),
                      jnp.stack([-v[..., 1], v[..., 0], zero], -1)], -2)


def self_field(points, tangents, second):
    """Field of a round conductor on its own axis per ampere (Landreman, Hurwitz & Antonsen 2025), shape (sample, 3).

    The derivatives are with respect to a parameter that runs from 0 to 1.
    """
    n, softening = len(points), CONDUCTOR_RADIUS**2 * np.exp(-0.5)
    d = points[:, None] - points[None]
    plain = (jnp.cross(tangents[None], d) / ((d**2).sum(-1) + softening)[..., None] ** 1.5).sum(1) * 1e-7 / n
    speed = jnp.linalg.norm(tangents, axis=-1)
    chord = 2 - 2 * jnp.cos(2 * np.pi * jnp.arange(n) / n)
    per_radian = speed[:, None] / (2 * np.pi)
    sampled = (chord / 2 * per_radian**3 / (chord * per_radian**2 + softening) ** 1.5).sum(1) * 2 * np.pi / n
    exact = jnp.log(64 * per_radian[:, 0] ** 2 / softening) / 2 - 1
    return plain + 1e-7 * (jnp.cross(tangents, second) / speed[:, None] ** 3) * (exact - sampled)[:, None]


class CoilDesign:
    """Gauss-Newton improvement of coils given as Fourier series (coil, xyz, [a0, b1, a1, b2, a2, ...]).

    `helicity` is 0 for a quasi-axisymmetric field and `nfp` for a quasi-helical one.
    """

    def __init__(self, nfp, series, currents, limits=Limits(), helicity=0, turns=12, steps=72, samples=64):
        self.nfp, self.limits, self.helicity = nfp, limits, helicity
        self.turns, self.steps, self.samples = turns, steps, samples
        self.shape = np.shape(series)
        u, k = 2 * np.pi * np.arange(samples) / samples, np.arange(1, self.shape[2] // 2 + 1)[:, None]

        def interleave(constant, sine, cosine):
            return np.concatenate([np.full((1, samples), constant), np.stack([sine, cosine], 1).reshape(-1, samples)])

        s, c, w = np.sin(k * u), np.cos(k * u), 2 * np.pi * k
        # High harmonics are scaled down so that they move less.
        self.scale = np.r_[1, np.repeat(k[:, 0] ** -1.5, 2)]
        self.basis = [interleave(1.0, s, c), interleave(0.0, w * c, -w * s), interleave(0.0, -(w**2) * s, -(w**2) * c)]
        self.current_unit = np.abs(currents).mean() / UNIT
        self.x = np.r_[(np.asarray(series) / self.scale).ravel(), np.asarray(currents) / self.current_unit]
        copies = []
        for angle in 2 * np.pi * np.arange(nfp) / nfp:
            rotation = np.array([[np.cos(angle), -np.sin(angle), 0], [np.sin(angle), np.cos(angle), 0], [0, 0, 1]])
            copies += [(rotation, 1.0), (rotation @ np.diag([1, -1, -1]), -1.0)]
        self.moves, self.signs = (np.array(part) for part in zip(*copies))
        self.damping = 1e-2
        self._residual = jax.jit(lambda x, plasma: self.residual(x, self.follow(x, plasma), plasma))
        self._jacobian = jax.jit(self.jacobian)

    @property
    def series(self):
        return self.x[: np.prod(self.shape)].reshape(self.shape) * self.scale

    @property
    def currents(self):
        return self.x[np.prod(self.shape) :] * self.current_unit

    # --- field lines -----------------------------------------------------------------------------------------------

    def _unpack(self, x):
        n = np.prod(self.shape)
        parts = jnp.split(x, [n, n + self.shape[0], n + self.shape[0] + LINES])
        return parts[0].reshape(self.shape) * self.scale, parts[1] * self.current_unit, parts[2], parts[3] / UNIT

    def _coils(self, series, currents):
        """Points, first and second derivatives of all coils, and their currents. The unique coils come first."""
        curves = [jnp.einsum("oij,cjs->ocsi", self.moves, series @ b).reshape(-1, self.samples, 3) for b in self.basis]
        return *curves, (self.signs[:, None] * currents[None]).ravel()

    def _plasma_field(self, p, plasma):
        """Trilinear interpolation of the plasma field at one point."""
        grid, frame = plasma["field"], plasma["frame"]
        r, period = jnp.hypot(p[0], p[1]), 2 * np.pi / self.nfp
        cos, sin = p[0] / r, p[1] / r
        u = jnp.stack([jnp.mod(jnp.arctan2(p[1], p[0]), period) / period * grid.shape[0], (r - frame[0]) / frame[2],
                       (p[2] - frame[1]) / frame[2]])
        i = jnp.floor(jax.lax.stop_gradient(u)).astype(int)
        t = u - i
        i = i.at[1:].set(jnp.clip(i[1:], 0, jnp.array(grid.shape[1:3]) - 2))
        b = 0.0
        for corner in np.ndindex(2, 2, 2):
            weight = jnp.prod(jnp.where(np.array(corner) == 1, t, 1 - t))
            b += weight * grid[(i[0] + corner[0]) % grid.shape[0], i[1] + corner[1], i[2] + corner[2]]
        return jnp.stack([b[0] * cos - b[1] * sin, b[0] * sin + b[1] * cos, b[2]])

    @staticmethod
    def _position(y, phi):
        return jnp.stack([y[0] * jnp.cos(phi), y[0] * jnp.sin(phi), y[1]])

    @staticmethod
    def _slope(y, phi, b):
        """d/dphi of (R, Z, integral of dl / B, integral of B dl)."""
        c, s = jnp.cos(phi), jnp.sin(phi)
        rate = y[0] / (b[1] * c - b[0] * s)
        return jnp.stack([rate * (b[0] * c + b[1] * s), rate * b[2], rate, (b @ b) * rate])

    def _integrate(self, x, plasma):
        """Runge-Kutta 4. Returns the states and |B| at every step, and state and field at every stage."""
        series, currents, starts, _ = self._unpack(x)
        points, tangents, _, all_currents = self._coils(series, currents)
        sources = points.reshape(-1, 3)
        elements = (tangents * all_currents[:, None, None] * 1e-7 / self.samples).reshape(-1, 3)
        h = 2 * np.pi / self.steps

        def slope(y, phi):
            p = jax.vmap(self._position, (0, None))(y, phi)
            b = _biot_savart(p, sources, elements) + jax.vmap(self._plasma_field, (0, None))(p, plasma)
            return jax.vmap(self._slope, (0, None, 0))(y, phi, b), b

        def step(y, k):
            phi, stages, fields, total, k_last = k * h, [], [], 0.0, 0.0
            for weight, shift in ((1, 0.0), (2, 0.5), (2, 0.5), (1, 1.0)):
                stage = y + shift * h * k_last
                k_last, b = slope(stage, phi + shift * h)
                total += weight * k_last
                stages.append(stage)
                fields.append(b)
            line = jnp.concatenate([y, jnp.linalg.norm(fields[0], axis=1)[:, None]], 1)
            return y + h / 6 * total, (line, jnp.stack(stages), jnp.stack(fields))

        start = jnp.stack([starts, *[jnp.zeros(LINES)] * 3], 1)
        return jax.lax.scan(step, start, jnp.arange(self.turns * self.steps))[1]

    def follow(self, x, plasma):
        """Field lines, shape (step, line, [R, Z, integral of dl / B, integral of B dl, |B|])."""
        return self._integrate(x, plasma)[0]

    def follow_with_derivative(self, x, plasma):
        """Field lines and their derivative with respect to all unknowns, from the variational equations."""
        series, currents, _, _ = self._unpack(x)
        points, tangents, _, all_currents = self._coils(series, currents)
        copies, unique, q = len(self.moves), self.shape[0], self.samples
        sources, per_ampere = points.reshape(-1, 3), (tangents * 1e-7 / q).reshape(-1, 3)
        current = jnp.repeat(all_currents, q)
        elements = per_ampere * current[:, None]
        basis, slope_basis = self.basis[0] * self.scale[:, None], self.basis[1] * self.scale[:, None] * 1e-7 / q
        steps, h = self.turns * self.steps, 2 * np.pi / self.steps

        lines, stages, fields = self._integrate(x, plasma)
        phi = jnp.broadcast_to(((jnp.arange(steps)[:, None] + np.array([0, 0.5, 0.5, 1])) * h)[..., None], (steps, 4, LINES))
        y, phi, b = stages.reshape(-1, 4), phi.ravel(), fields.reshape(-1, 3)
        positions = jax.vmap(self._position)(y, phi)

        def field_derivative(p):
            """dB / dp (3, 3) and dB / d(series, currents) (3, n)."""
            d = p - sources
            r2 = (d**2).sum(-1)
            w3 = 1 / (r2 * jnp.sqrt(r2))
            moment = jnp.cross(elements, d)
            per_segment = _cross_matrix(elements * w3[:, None]) - moment[:, :, None] * d[:, None] * (3 * w3 / r2)[:, None, None]
            by_point = per_segment.sum(0) + jax.jacfwd(self._plasma_field)(p, plasma)
            by_tangent = -_cross_matrix(d * (w3 * current)[:, None])

            def to_series(matrix, b):
                unique_coils = jnp.einsum("ocqij,ojk->cqik", matrix.reshape(copies, unique, q, 3, 3), self.moves)
                return jnp.einsum("cqik,mq->ickm", unique_coils, b)

            by_series = to_series(-per_segment, basis) + to_series(by_tangent, slope_basis)
            unit = (jnp.cross(per_ampere, d) * w3[:, None]).reshape(copies, unique, q, 3)
            by_current = jnp.einsum("ocqi,o->ic", unit, self.signs) * self.current_unit
            return by_point, jnp.concatenate([by_series.reshape(3, -1), by_current], 1)

        by_point, by_coils = jax.lax.map(field_derivative, positions, batch_size=128)
        to_position = jax.vmap(jax.jacfwd(self._position))(y, phi)
        slope_y = jax.vmap(jax.jacfwd(self._slope, 0))(y, phi, b)
        slope_b = jax.vmap(jax.jacfwd(self._slope, 2))(y, phi, b)
        n = by_coils.shape[2]
        a = (slope_y + slope_b @ by_point @ to_position).reshape(steps, 4, LINES, 4, 4)
        c = (slope_b @ by_coils).reshape(steps, 4, LINES, 4, n)
        c = jnp.concatenate([c, jnp.zeros((steps, 4, LINES, 4, 1))], -1)  # last column: the line's own start

        def step(v, stage):
            a, c = stage
            total, k_last = 0.0, 0.0
            for i, (weight, shift) in enumerate(((1, 0.0), (2, 0.5), (2, 0.5), (1, 1.0))):
                k_last = a[i] @ (v + shift * h * k_last) + c[i]
                total += weight * k_last
            return v + h / 6 * total, v

        start = jnp.zeros((LINES, 4, n + 1)).at[:, 0, -1].set(1.0)
        v = jax.lax.scan(step, start, (a, c))[1]
        first = (jnp.arange(steps)[:, None] * 4 * LINES + jnp.arange(LINES)).ravel()  # stage 0 of every step
        along = b[first] / jnp.linalg.norm(b[first], axis=1, keepdims=True)
        strength = jnp.einsum("ni,nij,njk,nkp->np", along, by_point[first], to_position[first], v.reshape(-1, 4, n + 1))
        strength = strength.at[:, :n].add(jnp.einsum("ni,nip->np", along, by_coils[first]))
        v = jnp.concatenate([v, strength.reshape(steps, LINES, 1, n + 1)], 2)
        out = jnp.zeros((steps, LINES, 5, len(x))).at[..., :n].set(v[..., :n])
        return lines, out.at[:, jnp.arange(LINES), :, n + jnp.arange(LINES)].set(jnp.moveaxis(v[..., -1], 1, 0))

    # --- objective -------------------------------------------------------------------------------------------------

    def measure(self, x, lines):
        series, currents, _, iota = self._unpack(x)
        points, tangents, second, all_currents = self._coils(series, currents)
        steps, per_period, unique = lines.shape[0], self.steps // self.nfp, self.shape[0]
        axis, surfaces = lines[:, 0], lines[:, 1:]
        m = jnp.arange(MODES)

        def asymmetry(zeta, strength, iota):
            a = jnp.cos(zeta[:, None] * m * (iota - self.helicity))
            c = jnp.linalg.solve(a.T @ a + 1e-9 * steps * jnp.eye(MODES), a.T @ strength)
            return (strength - a @ c) / c[0] / jnp.sqrt(steps)

        action = surfaces[:, :, 3]
        zeta = action / (action[-1] / ((steps - 1) * 2 * np.pi / self.steps))

        section, count = surfaces[::per_period], len(range(0, steps, per_period))
        sources, elements = points.reshape(-1, 3), (tangents * all_currents[:, None, None]).reshape(-1, 3) * 1e-7 / self.samples

        def flux(p, iota):
            """Fit the cross-section; its flux is the closed line integral of the vector potential of the coils."""
            angle, dense = 2 * np.pi * iota * jnp.arange(count) / self.nfp, 2 * np.pi * jnp.arange(48) / 48
            c, s, smooth = jnp.cos(angle[:, None] * m), jnp.sin(angle[:, None] * m[1:]), 1e-5 * count * m**4.0
            r = jnp.linalg.solve(c.T @ c + jnp.diag(smooth), c.T @ p[:, 0])
            z = jnp.linalg.solve(s.T @ s + jnp.diag(smooth[1:]), s.T @ p[:, 1])
            c_dense, s_dense = jnp.cos(dense[:, None] * m), jnp.sin(dense[:, None] * m)
            at = jnp.stack([c_dense @ r, jnp.zeros(48), s_dense[:, 1:] @ z], 1)
            potential = (1 / jnp.linalg.norm(at[:, None] - sources[None], axis=-1)) @ elements
            loop = potential[:, 0] * -(s_dense @ (m * r)) + potential[:, 2] * (c_dense[:, 1:] @ (m[1:] * z))
            return jnp.abs(loop.mean()) * 2 * np.pi, jnp.concatenate([p[:, 0] - c @ r, p[:, 1] - s @ z]) / jnp.sqrt(count)

        fluxes, misfit = jax.vmap(flux, (1, 0))(section, iota)
        phi, edge = 2 * np.pi * jnp.arange(steps) / self.steps, surfaces[:, -1]
        edge = jax.vmap(self._position)(edge, phi)[::3]
        to_all = points[:unique, :, None, None] - points[None, None]
        same = (jnp.arange(unique)[:, None] == jnp.arange(len(points)))[:, None]
        distance2 = (to_all**2).sum(-1)
        speed = jnp.linalg.norm(tangents[:unique], axis=-1)
        weight = jnp.where(same, 0.0, all_currents)[..., None] / jnp.where(same[..., None], 1.0, distance2) ** 1.5
        field = (jnp.cross(tangents[None, None], to_all) * weight[..., None]).sum((2, 3)) * 1e-7 / self.samples
        own = jax.vmap(self_field)(points[:unique], tangents[:unique], second[:unique])
        field += own * all_currents[:unique, None, None]
        along = tangents[:unique] / speed[..., None]
        return {
            "asymmetry": jax.vmap(asymmetry, (1, 1, 0))(zeta, surfaces[:, :, 4], iota),
            "axis": jnp.stack([axis[per_period, 0] - axis[0, 0], axis[per_period, 1]]),
            "field": axis[:, 4].mean(),
            "volume": surfaces[-1, :, 2],  # per flux
            "flux": fluxes, "misfit": misfit, "iota": iota,
            "plasma_distance": jnp.sqrt(((points[:unique, :, None] - edge[None, None]) ** 2).sum(-1).min(2)),
            "coil_distance": jnp.sqrt(jnp.where(same, 1e6, distance2.min(3)).min(2)),
            "curvature": jnp.linalg.norm(jnp.cross(tangents[:unique], second[:unique]), axis=-1) / speed**3,
            "force": jnp.linalg.norm(jnp.cross(along, field), axis=-1) * jnp.abs(all_currents[:unique, None]) / 1e6,
            "length": speed.mean(1).sum() * len(self.moves),
            "stretch": speed / speed.mean(1, keepdims=True) - 1,
        }

    def residual(self, x, lines, plasma):
        """What Gauss-Newton minimises, as a vector. Most weights turn a typical tolerance into 1."""
        q, limit = self.measure(x, lines), self.limits
        starts, trust = self._unpack(x)[2], plasma["trust"]  # low trust for surfaces next to an island
        spacing = (starts[1:-1] - starts[0]) / (starts[-1] - starts[0])
        volume, iota, coil = q["volume"], q["iota"], 3 / np.sqrt(self.samples)
        parts = [
            100 * q["asymmetry"] * trust[:, None],
            0.1 * q["misfit"] * trust[:, None],
            30 * q["axis"],
            30 * (q["flux"] / plasma["flux"] - 1) * plasma["size_from"],
            30 * (spacing - plasma["spacing"]),
            30 * (iota[2:] - 2 * iota[1:-1] + iota[:-2]),
            30 * (q["field"] / limit.field - 1),
            60 * _excess(limit.well - 1 + volume[-1] / volume[1]),
            100 * _excess(limit.twist[0] - iota),
            100 * _excess(iota - limit.twist[1]),
            30 * _excess(q["length"] / limit.coil_length - 1),
            6 * coil * _excess(limit.plasma_distance - q["plasma_distance"]),
            20 * coil * _excess(limit.coil_distance - q["coil_distance"]),
            10 * coil * _excess(q["curvature"] / limit.curvature - 1),
            3 * coil * _excess(q["force"] / limit.force - 1),
            0.05 * coil / 3 * q["stretch"],
        ]
        return jnp.concatenate([jnp.ravel(p) for p in parts])

    def jacobian(self, x, plasma):
        lines, derivative = self.follow_with_derivative(x, plasma)
        return jax.vmap(lambda e, d: jax.jvp(lambda x, y: self.residual(x, y, plasma), (x, lines), (e, d))[1], (0, -1), 1)(
            jnp.eye(len(x)), derivative)

    # --- public ----------------------------------------------------------------------------------------------------

    def improve(self, plasma, iterations=5, largest_step=0.6):
        """Improve the coils while the field of `plasma` (a solved `Plasma`) stays frozen. Returns the final cost."""
        root, rho = np.sqrt(SURFACES), np.r_[plasma.rho, 1]
        starts = np.r_[plasma.axis, np.interp(root, np.r_[0, rho], np.r_[plasma.axis, plasma.starts])]
        neighbours = [np.clip([np.searchsorted(rho, v) - 1, np.searchsorted(rho, v)], 0, len(rho) - 1) for v in root]
        torn = np.array([plasma.torn[i].any() for i in neighbours])
        torn[0] = False
        planes = len(plasma.tracer.phi) // self.nfp
        state = {"field": jnp.asarray(plasma.plasma_field[:planes], float), "frame": jnp.asarray(plasma.tracer.frame),
                 "trust": np.where(torn, 0.3, 1.0), "size_from": np.eye(len(root))[np.flatnonzero(~torn)[-1]],
                 "spacing": (starts[1:-1] - starts[0]) / (starts[-1] - starts[0]), "flux": np.ones(len(root))}
        x = np.r_[self.x, starts, np.interp(root, rho, plasma.iota) * UNIT]
        state["flux"] = np.array(self.measure(x, self.follow(x, state))["flux"])
        residual, coil_part = np.asarray(self._residual(x, state)), np.prod(self.shape)
        for _ in range(iterations):
            jacobian = np.asarray(self._jacobian(x, state))
            hessian, gradient, accepted = jacobian.T @ jacobian, jacobian.T @ residual, False
            for _ in range(14):
                scale = np.diag(hessian) + 1e-6 * np.trace(hessian) / len(x)
                step = -np.linalg.solve(hessian + self.damping * np.diag(scale), gradient)
                if np.linalg.norm(step[:coil_part]) > largest_step:
                    self.damping *= 3
                    continue
                trial = np.asarray(self._residual(x + step, state))
                accepted = np.isfinite(trial).all() and trial @ trial < residual @ residual
                if accepted:
                    break
                self.damping *= 5
            if not accepted:
                break
            x, residual, self.damping = x + step, trial, max(self.damping / 3, 1e-7)
        self.x = x[: len(self.x)]
        self.result = {k: np.asarray(v) for k, v in self.measure(x, self.follow(x, state)).items()}
        return residual @ residual

    def summary(self):
        q = self.result
        asymmetry = 100 * np.sqrt((q["asymmetry"] ** 2).sum(1))
        return (f"symmetry error {asymmetry[0]:.2f} to {asymmetry[-1]:.2f} %, twist {q['iota'][0]:.3f} to {q['iota'][-1]:.3f}, "
                f"well {100 * (1 - q['volume'][-1] / q['volume'][1]):+.1f} %, coil length {q['length']:.0f} m, "
                f"force {q['force'].max():.0f} MN/m, to plasma {q['plasma_distance'].min():.2f} m, "
                f"between coils {q['coil_distance'].min():.2f} m")
