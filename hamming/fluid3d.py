"""Ideal magnetohydrodynamics in closed 3D boxes: a plasma many ion orbits across behaves like this conducting fluid.

Piecewise linear reconstruction, HLLD fluxes, constrained transport (div B stays zero) and a two-stage Runge-Kutta step. Written
in MLX, so it runs on the GPU of a Mac, and slowly on any CPU. Many boxes of the same shape can run at once (first axis).

The walls conduct perfectly: the field that crosses them is frozen. Plasma that reaches cells with `sink` > 0 is absorbed.
Units: mu_0 = 1, so pressure and B^2/2 compare directly.
"""
from functools import partial

import mlx.core as mx
import numpy as np

GHOSTS = 2


def _cut(x, axis, front, back):
    index = [slice(None)] * x.ndim
    index[axis] = slice(front, x.shape[axis] - back)
    return x[tuple(index)]


def _shaped(values, axis):
    shape = [1] * 4
    shape[axis] = -1
    return mx.array(np.asarray(values, np.float32)).reshape(shape)


def _limited(a, b):
    """Van Leer slope from the differences to both neighbours."""
    ab = a * b
    return mx.where(ab > 0, 2 * ab / mx.where(ab > 0, a + b, 1.0), 0.0)


def _with_ghosts(w):
    """Mirror density, velocity, pressure and field at the walls; the velocity into the wall changes sign."""
    for d in range(3):
        n = w[0].shape[1 + d]
        index = mx.array(np.r_[np.arange(GHOSTS)[::-1], np.arange(n), n - 1 - np.arange(GHOSTS)])
        sign = np.ones(n + 2 * GHOSTS)
        sign[:GHOSTS] = sign[-GHOSTS:] = -1
        w = [mx.take(x, index, axis=1 + d) * (_shaped(sign, 1 + d) if m == 1 + d else 1.0) for m, x in enumerate(w)]
    return w


def _hlld(left, right, bn, gamma):
    """Flux through a face (Miyoshi and Kusano 2005). States: density, normal and two tangential velocities, pressure, two fields."""
    where = mx.where
    rl, ul, vl, wl, pl, yl, zl = left
    rr, ur, vr, wr, pr, yr, zr = right
    bn2 = bn * bn

    def fast(r, p, b2):
        a = gamma * p
        return mx.sqrt(0.5 * (a + b2 + mx.sqrt(mx.maximum((a + b2) ** 2 - 4 * a * bn2, 0.0))) / r)

    b2l, b2r = bn2 + yl * yl + zl * zl, bn2 + yr * yr + zr * zr
    c = mx.maximum(fast(rl, pl, b2l), fast(rr, pr, b2r))
    sl, sr = mx.minimum(ul, ur) - c, mx.maximum(ul, ur) + c
    ptl, ptr = pl + 0.5 * b2l, pr + 0.5 * b2r
    el = pl / (gamma - 1) + 0.5 * rl * (ul * ul + vl * vl + wl * wl) + 0.5 * b2l
    er = pr / (gamma - 1) + 0.5 * rr * (ur * ur + vr * vr + wr * wr) + 0.5 * b2r
    dl, dr = (sl - ul) * rl, (sr - ur) * rr
    sm = (dr * ur - dl * ul - ptr + ptl) / (dr - dl)
    pt = (dr * ptl - dl * ptr + rl * rr * (sr - ur) * (sl - ul) * (ur - ul)) / (dr - dl)
    rls, rrs = dl / (sl - sm), dr / (sr - sm)
    ql, qr = mx.sqrt(rls), mx.sqrt(rrs)
    al, ar = sm - mx.abs(bn) / ql, sm + mx.abs(bn) / qr

    def star(d, s, u, v, w, y, z, e, p):
        t = d * (s - sm) - bn2
        ok = mx.abs(t) > 1e-6 * pt
        inverse = where(ok, 1 / where(ok, t, 1.0), 0.0)
        f = bn * (sm - u) * inverse
        g = where(ok, (d * (s - u) - bn2) * inverse, 1.0)
        vs, ws, ys, zs = v - y * f, w - z * f, y * g, z * g
        vb, vbs = u * bn + v * y + w * z, sm * bn + vs * ys + ws * zs
        return vs, ws, ys, zs, ((s - u) * e - p * u + pt * sm + bn * (vb - vbs)) / (s - sm), vb, vbs

    vls, wls, yls, zls, els, vbl, vbls = star(dl, sl, ul, vl, wl, yl, zl, el, ptl)
    vrs, wrs, yrs, zrs, ers, vbr, vbrs = star(dr, sr, ur, vr, wr, yr, zr, er, ptr)
    sign, q = where(bn > 0, 1.0, -1.0), 1 / (ql + qr)
    vd = (ql * vls + qr * vrs + (yrs - yls) * sign) * q
    wd = (ql * wls + qr * wrs + (zrs - zls) * sign) * q
    yd = (ql * yrs + qr * yls + ql * qr * (vrs - vls) * sign) * q
    zd = (ql * zrs + qr * zls + ql * qr * (wrs - wls) * sign) * q
    vbd = sm * bn + vd * yd + wd * zd
    eld, erd = els - ql * (vbls - vbd) * sign, ers + qr * (vbrs - vbd) * sign

    from_left = sm >= 0

    def side(a, b):
        return where(from_left, a, b)

    r, u, v, w, p, y, z, e, vb = [side(*x) for x in ((rl, rr), (ul, ur), (vl, vr), (wl, wr), (ptl, ptr), (yl, yr), (zl, zr), (el, er), (vbl, vbr))]
    rs, vs, ws, ys, zs, es, ed = [side(*x) for x in ((rls, rrs), (vls, vrs), (wls, wrs), (yls, yrs), (zls, zrs), (els, ers), (eld, erd))]
    outer = side(sl < 0, sr > 0)
    a = where(outer, side(sl, sr), 0.0)
    b = where(outer & side(al < 0, ar > 0), side(al, ar), 0.0)
    return [r * u + a * (rs - r),
            r * u * u + p - bn2 + a * (rs * sm - r * u),
            r * u * v - bn * y + a * (rs * vs - r * v) + b * rs * (vd - vs),
            r * u * w - bn * z + a * (rs * ws - r * w) + b * rs * (wd - ws),
            (e + p) * u - bn * vb + a * (es - e) + b * (ed - es),
            u * y - v * bn + a * (ys - y) + b * (yd - ys),
            u * z - w * bn + a * (zs - z) + b * (zd - zs)]


def _primitive(u, b, limits):
    """Density, velocity, pressure and field in the cells, with floors; heavy enough that no wave exceeds the largest speed."""
    gamma, density_floor, pressure_floor, fastest = limits
    field = [0.5 * (_cut(b[d], 1 + d, 0, 1) + _cut(b[d], 1 + d, 1, 0)) for d in range(3)]
    b2 = field[0] ** 2 + field[1] ** 2 + field[2] ** 2
    r = mx.maximum(mx.maximum(u[0], density_floor), b2 / fastest ** 2)
    v = [u[1 + d] / r for d in range(3)]
    kinetic = 0.5 * r * (v[0] ** 2 + v[1] ** 2 + v[2] ** 2)
    p = mx.maximum((gamma - 1) * (u[4] - kinetic - 0.5 * b2), pressure_floor)
    return [r, u[1], u[2], u[3], p / (gamma - 1) + kinetic + 0.5 * b2], [r, *v, p, *field]


def _advance(u, b, w, ratio, gamma):
    """One Euler step; ratio = time step over cell size."""
    n = w[0].shape[1:]
    w = _with_ghosts(w)
    change, face_e = [0.0] * 5, {}
    for d in range(3):
        a, c = (d + 1) % 3, (d + 2) % 3
        axis, order = 1 + d, [0, 1 + d, 1 + a, 1 + c, 4, 5 + a, 5 + c]
        left, right = [], []
        for m in order:
            x = _cut(_cut(w[m], 1 + a, 1, 1), 1 + c, 1, 1)
            step = _cut(x, axis, 1, 0) - _cut(x, axis, 0, 1)
            slope = _limited(_cut(step, axis, 0, 1), _cut(step, axis, 1, 0))
            x = _cut(x, axis, 1, 1)
            left.append(_cut(x + 0.5 * slope, axis, 0, 1))
            right.append(_cut(x - 0.5 * slope, axis, 1, 0))
        bn = b[d]
        for e in (a, c):
            bn = mx.take(bn, mx.array(np.r_[0, np.arange(n[e]), n[e] - 1]), axis=1 + e)
        flux = _hlld(left, right, bn, gamma)
        for m in range(5):
            f = _cut(_cut(flux[m], 1 + a, 1, 1), 1 + c, 1, 1)
            change[order[m]] = change[order[m]] + _cut(f, axis, 1, 0) - _cut(f, axis, 0, 1)
        face_e[d, a], face_e[d, c] = flux[6], -flux[5]

    def pairs(x, axis):
        return _cut(x, axis, 0, 1) + _cut(x, axis, 1, 0)

    edge_e = []
    for c in range(3):   # electric field on the cell edges: face values, corrected with the cell centres (Gardiner and Stone 2005)
        d, a = (c + 1) % 3, (c + 2) % 3
        vd, va, bd, ba = [_cut(_cut(_cut(w[m], 1 + c, 2, 2), 1 + d, 1, 1), 1 + a, 1, 1) for m in (1 + d, 1 + a, 5 + d, 5 + a)]
        e = 0.5 * (pairs(_cut(face_e[d, c], 1 + c, 1, 1), 1 + a) + pairs(_cut(face_e[a, c], 1 + c, 1, 1), 1 + d))
        e = e - 0.25 * pairs(pairs(va * bd - vd * ba, 1 + d), 1 + a)
        for axis in (1 + d, 1 + a):   # no electric field along a perfect conductor
            inside = np.ones(e.shape[axis])
            inside[0] = inside[-1] = 0
            e = e * _shaped(inside, axis)
        edge_e.append(e)
    u = [x - ratio * dx for x, dx in zip(u, change)]
    new = []
    for d in range(3):
        a, c = (d + 1) % 3, (d + 2) % 3
        curl = (_cut(edge_e[c], 1 + a, 1, 0) - _cut(edge_e[c], 1 + a, 0, 1)) - (_cut(edge_e[a], 1 + c, 1, 0) - _cut(edge_e[a], 1 + c, 0, 1))
        new.append(b[d] - ratio * curl)
    return u, new


@partial(mx.compile)
def _step(u, b, w, t, end, h, sink, limits, courant):
    gamma, density_floor, pressure_floor, _ = limits
    speed = 3 * mx.sqrt((gamma * w[4] + w[5] ** 2 + w[6] ** 2 + w[7] ** 2) / w[0]) + mx.abs(w[1]) + mx.abs(w[2]) + mx.abs(w[3])
    dt = mx.minimum(3 * courant * h / speed.max(axis=(1, 2, 3), keepdims=True), mx.maximum(end - t, 0.0))
    u1, b1 = _advance(u, b, w, dt / h, gamma)
    u1, w1 = _primitive(u1, b1, limits)
    u2, b2 = _advance(u1, b1, w1, dt / h, gamma)
    b = [0.5 * (x + y) for x, y in zip(b, b2)]
    _, w = _primitive([0.5 * (x + y) for x, y in zip(u, u2)], b, limits)
    keep = mx.exp(-sink * dt)
    r = mx.where(sink > 0, mx.maximum(density_floor + (w[0] - density_floor) * keep, density_floor), w[0])
    p = mx.where(sink > 0, pressure_floor + (w[4] - pressure_floor) * keep, w[4])
    v = [x * keep for x in w[1:4]]
    energy = p / (gamma - 1) + 0.5 * r * (v[0] ** 2 + v[1] ** 2 + v[2] ** 2) + 0.5 * (w[5] ** 2 + w[6] ** 2 + w[7] ** 2)
    u, w = _primitive([r, *[r * x for x in v], energy], b, limits)
    return u, b, w, t + dt


def run(u, b, sink, h, duration, gamma=5 / 3, density_floor=0.05, pressure_floor=2e-3, fastest=3.0, courant=0.3):
    """Advance a batch of boxes. Returns the new u and b.

    u: conserved density, momentum (3) and energy, shape (batch, 5, nx, ny, nz)
    b: field through the lower face of every cell, shape (batch, 3, nx + 1, ny + 1, nz + 1)
    sink: absorption rate, shape (batch, nx, ny, nz); h: cell size of every box, shape (batch,)
    """
    parts = [(slice(None), slice(None), slice(-1), slice(-1)), (slice(None), slice(-1), slice(None), slice(-1)), (slice(None), slice(-1), slice(-1), slice(None))]
    limits = tuple(mx.array(float(x)) for x in (gamma, density_floor, pressure_floor, fastest))
    um, bm = [mx.array(u[:, m].astype(np.float32)) for m in range(5)], [mx.array(b[:, d][parts[d]].astype(np.float32)) for d in range(3)]
    h = mx.array(np.asarray(h, np.float32)).reshape(-1, 1, 1, 1)
    sink, end, t = mx.array(sink.astype(np.float32)), mx.full(h.shape, float(duration)), mx.zeros_like(h)
    um, w = _primitive(um, bm, limits)
    while float(t.min()) < duration * (1 - 1e-6):
        before = float(t.min())
        for _ in range(20):
            um, bm, w, t = _step(um, bm, w, t, end, h, sink, limits, mx.array(courant))
            mx.async_eval(um, bm, w, t)
        if not float(t.min()) > before:
            raise FloatingPointError("the time step collapsed")
    out = np.zeros(b.shape, np.float32)
    for d in range(3):
        out[:, d][parts[d]] = np.array(bm[d])
    return np.stack([np.array(x) for x in um], 1), out


class Box:
    """Grid of nx x nx x nz cubic cells of size h around the origin, with an absorbing layer at the walls."""

    def __init__(self, nx, nz, h):
        self.shape, self.h, self.width, self.height = (nx, nx, nz), h, nx * h, nz * h
        self.faces = [(np.arange(n + 1) - n / 2) * h for n in self.shape]
        self.centres = [x[:-1] + h / 2 for x in self.faces]
        self.cells = np.meshgrid(*self.centres, indexing="ij")
        self.to_wall = np.min([n * h / 2 - abs(x) for n, x in zip(self.shape, self.cells)], axis=0)
        self.sink = np.where(self.to_wall < 1.6 * h, 5.0, 0.0)

    def edges(self, c):
        """Middle points of the cell edges along direction c, where component c of a vector potential belongs."""
        return np.meshgrid(*[self.centres[d] if d == c else self.faces[d] for d in range(3)], indexing="ij")

    def curl(self, a):
        """Field through the cell faces from a vector potential on the edges; free of sources by construction."""
        b = np.zeros((3, *[n + 1 for n in self.shape]))
        b[0][:, :-1, :-1] = np.diff(a[2], axis=1) - np.diff(a[1], axis=2)
        b[1][:-1, :, :-1] = np.diff(a[0], axis=2) - np.diff(a[2], axis=0)
        b[2][:-1, :-1, :] = np.diff(a[1], axis=0) - np.diff(a[0], axis=1)
        return b / self.h


def cell_field(b):
    return 0.5 * np.stack([b[0][:-1, :-1, :-1] + b[0][1:, :-1, :-1], b[1][:-1, :-1, :-1] + b[1][:-1, 1:, :-1], b[2][:-1, :-1, :-1] + b[2][:-1, :-1, 1:]])


def conserved(density, velocity, pressure, b, gamma=5 / 3):
    energy = pressure / (gamma - 1) + 0.5 * density * (velocity ** 2).sum(0) + 0.5 * (cell_field(b) ** 2).sum(0)
    return np.stack([density, *(density * velocity), energy])


def pressure(u, b, gamma=5 / 3):
    return (gamma - 1) * (u[4] - 0.5 * (u[1:4] ** 2).sum(0) / u[0] - 0.5 * (cell_field(b) ** 2).sum(0))
