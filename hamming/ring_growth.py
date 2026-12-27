"""How fast a ring drawn by ring_design.balance tilts, turns oval or triangular: linear fluid theory on (r, z), seconds per answer.

The state holds velocity, vector potential, pressure and density of a deformation e^(i n angle). Its fastest growth is an eigenvalue of a sparse
matrix. Outside the closed surfaces the gas is thick, slow and a poor conductor; without that the grid breeds modes of its own there.
"""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as sla

GAMMA = 5 / 3
OUTSIDE = 0.04      # depth over which the plasma turns into the outside
STICKY = 0.05       # viscosity outside
DRAG = 3.0          # and friction
FASTEST = 3.0       # Alfven speed at which density is raised, outside mostly


def derivatives(nr, nz, h, hz, axis, wall):
    """d/dr, d/dz and the plain second derivatives. axis: +1 for a function even in r, -1 for an odd one; wall: +1 flat there, -1 zero there."""
    def line(n, h, first, last):
        one = sp.diags([-np.ones(n - 1), np.ones(n - 1)], [-1, 1]).tolil()
        two = sp.diags([np.ones(n - 1), np.full(n, -2.0), np.ones(n - 1)], [-1, 0, 1]).tolil()
        one[0, 0], one[-1, -1] = -first, last
        two[0, 0], two[-1, -1] = first - 2, last - 2
        return one / 2 / h, two / h ** 2
    (d_r, d_rr), (d_z, d_zz) = line(nr, h, axis, wall), line(nz, hz, wall, wall)
    i_r, i_z = sp.identity(nr), sp.identity(nz)
    return sp.kron(d_r, i_z).tocsr(), sp.kron(i_r, d_z).tocsr(), (sp.kron(d_rr, i_z) + sp.kron(i_r, d_zz)).tocsr()


def matrix(table, n, viscosity, resistance, outer_resistance):
    """The state changes at the rate matrix @ state."""
    shape = table["density"].shape
    grid, size = (*shape, table["h"], table["hz"]), shape[0] * shape[1]
    r = np.repeat(table["r"], shape[1])
    over_r, none, parity = sp.diags(1 / r), sp.csr_matrix((size, size)), (-1) ** n
    around = 1j * n * over_r

    def diag(f):
        return sp.diags(np.ravel(f))

    def product(a, b):
        return [[sum((a[i][k] @ b[k][j] for k in range(3)), none) for j in range(3)] for i in range(3)]

    def cross(b, sign):
        """sign +1: X -> X x b; -1: X -> b x X."""
        b = [sign * diag(f) for f in b]
        return [[none, b[2], -b[1]], [-b[2], none, b[0]], [b[1], -b[0], none]]
    # scalars and z parts are even or odd in r as n is, r and angular parts the other way round
    even_r, d_z, even_2 = derivatives(*grid, parity, -1)
    odd_r, _, odd_2 = derivatives(*grid, -parity, -1)
    free_r, free_z, free_2 = derivatives(*grid, parity, 1)
    even_2, odd_2, free_2 = even_2 + over_r @ even_r, odd_2 + over_r @ odd_r, free_2 + over_r @ free_r
    round_even, round_odd = derivatives(*grid, 1, 1)[0], derivatives(*grid, -1, 1)[0]

    inside = np.clip(table["depth"].ravel() / OUTSIDE, 0, 1)
    b = [table[k].ravel() for k in ("radial", "toroidal", "axial")]
    current = [-inside * (free_z @ b[1]), inside * (free_z @ b[0] - round_even @ b[2]), inside * (round_odd @ b[1] + b[1] / r)]
    p, density, speed = (table[k].ravel() for k in ("pressure", "density", "speed"))
    light = sp.diags(1 / np.maximum(np.maximum(density, 0.05), sum(f ** 2 for f in b) / FASTEST ** 2))
    carried = 1j * n * diag(speed / r)

    curl = [[none, -d_z, around], [d_z, none, -even_r], [-around, odd_r + over_r, none]]
    bend, press = product(cross(b, 1), product(curl, curl)), product(cross(current, -1), curl)

    def spread(amount):
        """A diffusion of vectors in round coordinates."""
        d, flat = diag(amount), n * n * over_r @ over_r
        odd, even, mix = d @ (odd_2 - flat - over_r @ over_r), d @ (even_2 - flat), d @ (2j * n * over_r @ over_r)
        return [[odd, -mix, none], [mix, odd, none], [none, none, even]]
    thick, poor, slow = spread(viscosity + STICKY * (1 - inside)), spread(resistance + outer_resistance * (1 - inside)), diag(DRAG * (1 - inside))
    turning = [[none, 2 * diag(speed / r), none], [-diag(round_odd @ speed + speed / r), none, -diag(free_z @ speed)], [none] * 3]
    drift = product(cross([0 * speed, speed, 0 * speed], -1), curl)
    push = cross(b, 1)
    slopes = {k: (round_even @ f, 0 * f, free_z @ f) for k, f in (("p", p), ("density", density))}
    diverge = [odd_r + over_r, around, d_z]
    decay = -carried + resistance * (free_2 - n * n * over_r @ over_r)

    rows = []
    for i, gradient in enumerate((free_r, around, free_z)):
        rows.append([thick[i][j] + turning[i][j] - (carried + slow if i == j else none) for j in range(3)]
                    + [light @ (bend[i][j] + press[i][j]) for j in range(3)] + [-light @ gradient, light @ diag(speed ** 2 / r) if i == 0 else none])
    for i in range(3):
        rows.append([push[i][j] for j in range(3)] + [drift[i][j] + poor[i][j] for j in range(3)] + [none, none])
    rows.append([-diag(slopes["p"][j]) - GAMMA * diag(p) @ diverge[j] for j in range(3)] + [none] * 3 + [decay, none])
    rows.append([-diag(slopes["density"][j]) - diag(density) @ diverge[j] for j in range(3)] + [none] * 4 + [decay])
    return sp.bmat(rows, format="csc")


def fastest(table, n, near, viscosity=5e-4, resistance=5e-4, outer_resistance=0.005, count=5):
    """Growth and turning of the modes nearest to the complex number `near`, fastest growing first."""
    m = matrix(table, n, viscosity, resistance, outer_resistance)
    solver = sla.splu(m - near * sp.identity(m.shape[0], dtype=complex, format="csc"), permc_spec="COLAMD")
    values = sla.eigs(sla.LinearOperator(m.shape, solver.solve, dtype=complex), k=count, which="LM", tol=1e-6, return_eigenvectors=False,
                      v0=np.ones(m.shape[0], complex))
    return sorted(near + 1 / values, key=lambda w: -w.real)


SPEEDS = {1: (0.3, 0.8), 2: (0.72,), 3: (0.8,), 4: (0.85,)}      # where to look: turning per wave over the fastest spin


def growth(table, n):
    """Of the tilt (n = 1), oval (2) or triangle (3), without help from resistance."""
    spin = (table["speed"] / table["r"][:, None]).min()
    return max((fastest(table, n, 0.12 - 1j * n * share * spin)[0] for share in SPEEDS[n]), key=lambda w: w.real)


def torn_growth(table, n):
    """Of the oval that lives on resistance where the pitch is 1/2 (n = 2) or the triangle where it is 2/3 (3). They turn with that layer."""
    spin = (table["speed"] / table["r"][:, None]).min()
    share, slowest, quickest = {2: (0.82, 1.2, 2.3), 3: (0.42, 0.9, 1.8)}[n]
    found = [w.real for w in fastest(table, n, 0.12 - 1j * n * share * spin, 1e-4, 2e-3, 0.0, 6) if slowest < w.imag < quickest]
    return max(found, default=-0.3)
