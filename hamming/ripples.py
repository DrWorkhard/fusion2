"""Growth of infinitely fine ripples on each closed surface of a steady ring that spins, in ideal fluid theory.

Ripples finer than the grid of the 3D simulation decide whether a large plasma can hold its pressure: only orbits calm them, and in a power
plant the orbits are tiny. In the limit of many waves around the axis every surface can be followed on its own, along one field line
(ballooning theory). The spin may differ from surface to surface. A core that spins faster than the edge calms the ripples, a slower one feeds
them; it takes both the spin and its slope.

A fluid element on the line is displaced by X e + Y B, with B the field, k the direction in which the ripple varies and e = B x k / B^2.
The equations are those of Frieman and Rotenberg (1960) in the frame that turns with the surface, with Coriolis and centrifugal force.
Vectors are (outwards, around, up). Times are Alfven times.
"""
import contourpy
import numba
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as sla
from scipy.interpolate import RectBivariateSpline
from scipy.ndimage import gaussian_filter1d

from hamming.fluid3d import pressure
from hamming.spinning_ring import FLOOR

GAMMA = 5 / 3
POINTS = 64     # along the line for one turn the short way
TURNS = 4       # followed to each side
LAYERS = np.linspace(0.03, 0.95, 47)   # depths of the surfaces on which the profiles are measured
SMOOTH = 2      # layers over which their slopes are averaged


def slope(f, x):
    return np.gradient(gaussian_filter1d(f, SMOOTH, mode="nearest"), x)


def dot(u, v):
    return (u * v).sum(0)


def turned(u):
    """The unit vector along the axis, times u."""
    return np.array([-u[1], u[0], 0 * u[0]])


def round_part(ring):
    """What `surfaces` needs of a 3D ring: flux on the edges in r and the faces in z, the rest on the cells between them."""
    return dict(r=ring.edges_r, z=ring.box.faces[2], flux=ring._poloidal_flux(), toroidal=ring._toroidal_field(),
                pressure=ring._columns(np.maximum(pressure(ring.u, ring.b) - FLOOR, 0)), density=ring._columns(ring.u[0]))


def surfaces(part):
    """One table for each of LAYERS with the round part of the ring along one turn of a field line."""
    keep = part["r"] <= 1.05
    r, z = part["r"][keep], part["z"]
    middle, height = (part["r"][1:] + part["r"][:-1]) / 2, (z[1:] + z[:-1]) / 2
    flux = gaussian_filter1d(gaussian_filter1d(part["flux"][keep], 1, axis=0), 1, axis=1)
    psi = RectBivariateSpline(r, z, flux, kx=4, ky=4)
    fine_r, fine_z = np.linspace(r[0], r[-1], 400), np.linspace(z[0], z[-1], 500)
    grid = psi(fine_r, fine_z)
    contours = contourpy.contour_generator(fine_z, fine_r, grid)

    def table(f):
        return RectBivariateSpline(middle[middle < 1.04], height, f[middle < 1.04])
    current = table(part["toroidal"] * middle[:, None])   # radius times the field around the axis, constant on a surface
    heat = table(part["pressure"])
    density = table(part["density"])

    lines, means = [], []
    for depth in LAYERS:
        up, out = max(contours.lines(depth * grid.min()), key=len)[:-1].T
        psi_r, psi_z = psi.ev(out, up, dx=1), psi.ev(out, up, dy=1)
        if (psi_r * (np.roll(up, -1) - up) - psi_z * (np.roll(out, -1) - out)).sum() < 0:   # follow the field, not against it
            up, out = up[::-1], out[::-1]
        field = np.hypot(psi.ev(out, up, dx=1), psi.ev(out, up, dy=1)) / out
        step = np.hypot(np.roll(out, -1) - out, np.roll(up, -1) - up) / (field + np.roll(field, -1)) * 2
        weight = step + np.roll(step, 1)
        mean = [(f.ev(out, up) * weight).sum() / weight.sum() for f in (current, heat, density)]
        lines.append((out, up, np.concatenate([[0], np.cumsum(step)])))
        means.append([depth * grid.min(), *mean, mean[0] * (step / ((out + np.roll(out, -1)) / 2) ** 2).sum() / 2 / np.pi])
    x, current, heat, density, pitch = np.array(means).T
    current_slope, heat_slope, density_slope = [slope(f, x) for f in (current, heat, density)]
    current = gaussian_filter1d(current, SMOOTH, mode="nearest")

    tables = []
    for i, (out, up, tau) in enumerate(lines):
        h = tau[-1] / POINTS

        def even(f):
            return np.interp((np.arange(POINTS) + 0.5) * h, tau, np.append(f, f[0]))
        d = {(a, b): psi.ev(out, up, dx=a, dy=b) for a, b in ((1, 0), (0, 1), (2, 0), (1, 1), (0, 2))}
        steep = d[1, 0] ** 2 + d[0, 1] ** 2
        steep_slope = 2 * (d[1, 0] ** 2 * d[2, 0] + 2 * d[1, 0] * d[0, 1] * d[1, 1] + d[0, 1] ** 2 * d[0, 2]) / steep   # across surfaces
        out_slope = d[1, 0] / steep
        # how the winding of the line changes from one surface to the next
        stretch = (d[2, 0] - d[1, 0] / out + d[0, 2]) / steep - steep_slope / steep + 2 * out_slope / out
        shear = even(current[i] / out ** 2 * (current_slope[i] / current[i] + stretch - 2 * out_slope / out))
        r, psi_r, psi_z = even(out), even(d[1, 0]), even(d[0, 1])
        steep = psi_r ** 2 + psi_z ** 2
        b = np.array([-psi_z / r, current[i] / r, psi_r / r])
        b2 = dot(b, b)
        unit = b / np.sqrt(b2)
        along = (8 * (np.roll(unit, -1, 1) - np.roll(unit, 1, 1)) - np.roll(unit, -2, 1) + np.roll(unit, 2, 1)) / 12 / h
        bend = (along + turned(unit) * b[1] / r) / np.sqrt(b2)
        across = np.array([psi_r, 0 * r, psi_z])
        tables.append(dict(
            depth=LAYERS[i], pitch=abs(pitch[i]), flux=x[0] / LAYERS[0], h=h, r=r, b=b, b2=b2, bend=bend, shear=shear,
            e0=across / steep, e1=np.cross(b.T, across.T).T / b2, heat=max(heat[i], 1e-6), heat_slope=heat_slope[i],
            density=density[i], density_slope=density_slope[i]))
    for table, change in zip(tables, np.gradient([(t["r"] ** 2).mean() for t in tables], x)):
        table["r2_slope"] = change
    return tables


def growth(surface, spin, spin_slope=0.0):
    """Growth rate of the fastest ripple; at or below zero: calm, -inf: torn apart at once. spin: of this surface; spin_slope: its change per unit of depth.

    With a slope the place where the ripple stands upright wanders. Without one, or with one too weak against the shear of the field, it stays, and each
    eighth of the turn is tried.
    """
    if equations(surface, spin, spin_slope)[1]["tilt"]:
        return follow(surface, spin, spin_slope)
    return max(frozen(surface, spin, start, spin_slope) for start in range(0, POINTS, POINTS // 8))


def equations(surface, spin, spin_slope, start=0, periods=12, duration=120.0):
    """What `rate` needs of the line, and how to follow it in time."""
    s, n = {k: np.roll(v, -start, -1) if np.ndim(v) else v for k, v in surface.items()}, 2 * TURNS + 1
    h, r, b2 = s["h"], np.tile(s["r"], n), np.tile(s["b2"], n)
    b, bend, e0, e1 = (np.tile(s[k], (1, n)) for k in ("b", "bend", "e0", "e1"))
    wound = np.cumsum(np.tile(s["shear"], n)) * h
    wound -= wound[TURNS * POINTS]
    turn = s["shear"].sum() * h
    spin_flux = spin_slope / s["flux"]                                # change of the spin per unit of flux
    if abs(spin_flux) > 0.02 * abs(turn):    # after one period the ripple looks the same one turn further along the line
        period = abs(turn / spin_flux)
        periods, tilt = max(6, int(np.ceil(duration / 2 / period))), float(np.sign(spin_flux) * abs(turn) / period)
    else:
        period, tilt = duration / periods, 0.0
    swell = np.exp(s["density"] / s["heat"] * spin ** 2 * (r ** 2 - (r ** 2).mean()) / 2)   # the spin presses the plasma outwards
    p, p_slope, density, density_slope = (s[k] * swell for k in ("heat", "heat_slope", "density", "density_slope"))
    push = s["density"] / s["heat"] * spin ** 2 / 2
    push_slope = push * (s["density_slope"] / s["density"] - s["heat_slope"] / s["heat"]) + s["density"] / s["heat"] * spin * spin_flux
    lean = push_slope * (r ** 2 - (s["r"] ** 2).mean()) - push * s["r2_slope"]         # and differently on each surface
    p_slope, density_slope = p_slope + p * lean, density_slope + density * lean
    line = float(h), r, b2, b, bend, e0, e1, wound, tilt, density, density_slope, p, p_slope, float(spin), float(spin_flux)
    return line, dict(h=h, density=density, e0=e0, b2=b2, periods=periods, period=period, tilt=tilt, turn=turn)


@numba.njit(fastmath=True)
def rate(t, state, change, h, r, b2, b, bend, e0, e1, wound, tilt, density, density_slope, p, p_slope, spin, spin_flux):
    """Writes the rate of change of (X, its speed, Y, its speed) along the line into `change`."""
    x, x_speed, y, y_speed = state
    m = len(r)
    size, curve, squeeze, tension, far = np.empty(m), np.empty(m), np.empty(m), np.zeros(m + 1), np.empty(m)
    e = e0 + (wound + tilt * t) * e1

    def along(f, i):
        return (8 * (f[i + 1] - f[i - 1]) - f[i + 2] + f[i - 2]) / 12 / h if 2 <= i < m - 2 else 0.0
    for i in range(m):
        size[i] = e[0, i] ** 2 + e[1, i] ** 2 + e[2, i] ** 2
        curve[i] = 2 * (e[0, i] * bend[0, i] + e[1, i] * bend[1, i] + e[2, i] * bend[2, i])
        far[i] = r[i] * (x[i] * e[0, i] + y[i] * b[0, i])
        squeeze[i] = (b2[i] * (along(y, i) - curve[i] * x[i]) - density[i] * spin ** 2 * far[i]) / (b2[i] + GAMMA * p[i])
        if i:
            tension[i] = (size[i] + size[i - 1]) / 2 * (x[i] - x[i - 1]) / h
    swollen = GAMMA * p * squeeze
    for i in range(m):
        outward = density[i] * spin ** 2 * r[i]
        p_moved = x[i] * p_slope[i] + outward / r[i] * far[i]
        density_moved = x[i] * density_slope[i] + density[i] / p[i] * outward / r[i] * far[i]
        c0, c1, c2 = tilt * e1[0, i], tilt * e1[1, i], tilt * e1[2, i]
        e_around_b = e[1, i] * b[0, i] - e[0, i] * b[1, i]
        force_e = ((tension[i + 1] - tension[i]) / h + curve[i] * (p_moved + swollen[i])
                   - spin ** 2 * r[i] * e[0, i] * (density[i] * squeeze[i] + density_moved) - 2 * density[i] * r[i] * e[0, i] * x[i] * spin * spin_flux
                   - 2 * density[i] * spin * (x[i] * (e[1, i] * c0 - e[0, i] * c1) + y_speed[i] * e_around_b))
        force_b = (along(swollen, i) + density[i] * spin ** 2 * (along(far, i) - r[i] * b[0, i] * squeeze[i])
                   - 2 * density[i] * spin * (x[i] * (b[1, i] * c0 - b[0, i] * c1) - x_speed[i] * e_around_b))
        change[0, i], change[2, i] = x_speed[i], y_speed[i]
        change[1, i] = (force_e / density[i] - 2 * (e[0, i] * c0 + e[1, i] * c1 + e[2, i] * c2) * x_speed[i]) / size[i]
        change[3, i] = force_b / density[i] / b2[i]


@numba.njit(fastmath=True)
def march(state, steps, dt, line):
    """Runge-Kutta steps, in place."""
    k1, k2, k3, k4 = np.empty_like(state), np.empty_like(state), np.empty_like(state), np.empty_like(state)
    for i in range(steps):
        t = i * dt
        rate(t, state, k1, *line)
        rate(t + dt / 2, state + dt / 2 * k1, k2, *line)
        rate(t + dt / 2, state + dt / 2 * k2, k3, *line)
        rate(t + dt, state + dt * k3, k4, *line)
        state += dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        if i % 4 == 0:       # remove waves of two cells
            state[:, 2:-2] -= 0.01 * (state[:, 4:] - 4 * state[:, 3:-1] + 6 * state[:, 2:-2] - 4 * state[:, 1:-3] + state[:, :-4])
        state[:, :3] = 0
        state[:, -3:] = 0


def frozen(surface, spin, start, spin_slope=0.0):
    """While the ripple does not wander nothing changes in time: the growth is an eigenvalue. The matrix is found by probing every 16th point at once."""
    gap, line, known = 16, *equations(surface, spin, spin_slope, start)
    m = len(known["density"])
    points, rows, columns, values = np.arange(m), [], [], []
    for column in range(4):
        for offset in range(gap):
            state, answers, probed = np.zeros((4, m)), np.empty((4, m)), np.arange(offset, m, gap)
            state[column, probed] = 1
            rate(0.0, state, answers, *line)
            nearest = probed[np.clip((points - offset + gap // 2) // gap, 0, len(probed) - 1)]
            for row, answer in enumerate(answers):
                hit = np.flatnonzero((abs(answer) > 1e-12) & (abs(nearest - points) < gap // 2))
                rows.append(hit + row * m)
                columns.append(nearest[hit] + column * m)
                values.append(answer[hit])
    matrix = sp.csr_matrix((np.concatenate(values), (np.concatenate(rows), np.concatenate(columns))), shape=(4 * m, 4 * m))
    matrix -= 0.002 / known["h"] * sp.kron(sp.identity(4), sp.diags([1.0, -4.0, 6.0, -4.0, 1.0], [-2, -1, 0, 1, 2], (m, m)))   # against waves of two cells
    inner = np.tile((points >= 3) & (points < m - 3), 4)
    matrix = matrix.tocsr()[inner][:, inner].tocsc()
    start = np.ones(matrix.shape[0])
    return max(nearest_growth(matrix, start, near) for near in (0.4, 2.0))        # steep edges have ripples of 2 and more


def nearest_growth(matrix, start, near):
    """A growing ripple stands alone and is found in a few steps. The calm ones crowd together, so waiting for all of them would take forever."""
    try:
        found = sla.eigs(matrix, k=6, sigma=near, return_eigenvectors=False, tol=1e-3, v0=start, maxiter=20)
    except sla.ArpackNoConvergence as stopped:
        found = stopped.eigenvalues
    return float(max(found.real, default=0.0))


def follow(surface, spin, spin_slope):
    line, known = equations(surface, spin, spin_slope)
    h, density, e0, b2, periods, period, tilt, turn = known.values()
    steps = int(np.ceil(period / h / np.sqrt(density.min())))
    dt, sizes, m = period / steps, [], len(density)
    state = np.zeros((4, m))
    state[0] = np.random.default_rng(0).normal(size=m) * np.exp(-2 * ((np.arange(m) - m / 2) / POINTS) ** 2)
    for _ in range(periods):
        march(state, steps, dt, line)
        if tilt:
            shift = POINTS if tilt * turn > 0 else -POINTS
            state = np.roll(state, shift, 1)
            (state[:, :shift] if shift > 0 else state[:, shift:])[:] = 0
        size = np.sqrt((((state[0] ** 2 + state[1] ** 2 * density) * dot(e0, e0)) + state[3] ** 2 * b2 * density).sum())
        if not size > 1e-6:   # torn apart by the sliding layers faster than it can follow the field
            return -np.inf
        sizes.append(np.log(size))
        state /= size
    return np.mean(sizes[periods // 2:]) / period
