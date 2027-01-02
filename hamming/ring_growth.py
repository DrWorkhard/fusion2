"""How fast a ring drawn by ring_design.balance tilts, turns oval or triangular: linear fluid theory on (r, z), a minute per answer.

The state holds velocity, vector potential, pressure and density of a deformation e^(i n angle). Its fastest growth is an eigenvalue of a sparse
matrix. The ring sits in a metal shell. Between them the gas is thick, slow and a poor conductor; without that the grid breeds modes of its own there.
"""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as sla

from hamming.sparse_solver import factor

GAMMA = 5 / 3
OUTSIDE = 0.04      # depth over which the plasma turns into the outside
STICKY = 0.05       # viscosity outside
DRAG = 3.0          # and friction
GRAIN = 0.0004      # damping of waves two to four cells long, which the grid makes unstable in a good conductor; 12 cells: below 0.001. With one power of the Laplacian less it also held a triangle that grows
SHELL = 0.15        # open flux, over the flux the ring traps, between ring and metal shell; the shell follows the field there and leaves the axis open
FASTEST = 3.0       # Alfven speed at which density is raised, outside mostly


def derivatives(nr, nz, h, hz, axis, wall):
    """d/dr, d/dz and the plain second derivatives. axis: +1 for a function even in r, -1 for an odd one; wall: +1 flat there, -1 zero there."""
    def line(n, h, first, last):
        one = sp.diags([1.0, -8.0, 8.0, -1.0], [-2, -1, 1, 2], shape=(n, n)).tolil()        # fourth order: the core triangle has layers a few cells thin
        two = sp.diags([np.ones(n - 1), np.full(n, -2.0), np.ones(n - 1)], [-1, 0, 1]).tolil()
        one[0, 0] -= 8 * first
        one[0, 1] += first
        one[1, 0] += first
        one[-1, -1] += 8 * last
        one[-1, -2] -= last
        one[-2, -1] -= last
        two[0, 0], two[-1, -1] = first - 2, last - 2
        return one / 12 / h, two / h ** 2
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
    whirl = product(curl, curl)
    bend, press = product(cross(b, 1), whirl), product(cross(current, -1), curl)

    def spread(amount):
        """A diffusion of vectors in round coordinates."""
        d, flat = diag(amount), n * n * over_r @ over_r
        odd, even, mix = d @ (odd_2 - flat - over_r @ over_r), d @ (even_2 - flat), d @ (2j * n * over_r @ over_r)
        return [[odd, -mix, none], [mix, odd, none], [none, none, even]]
    thick, poor, slow = spread(viscosity + STICKY * (1 - inside)), spread(np.full(size, resistance)), diag(DRAG * (1 - inside))
    leak = diag(-outer_resistance * (1 - inside))      # it varies, and eta times the Laplacian of A would then make field from nothing
    poor = [[poor[i][j] + leak @ whirl[i][j] for j in range(3)] for i in range(3)]
    fine = spread(np.ones(size))
    fine = [[GRAIN * table["h"] ** 5 * f for f in row] for row in product(fine, product(fine, fine))]
    turning = [[none, 2 * diag(speed / r), none], [-diag(round_odd @ speed + speed / r), none, -diag(free_z @ speed)], [none] * 3]
    drift = product(cross([0 * speed, speed, 0 * speed], -1), curl)
    push = cross(b, 1)
    slopes = {k: (round_even @ f, 0 * f, free_z @ f) for k, f in (("p", p), ("density", density))}
    diverge = [odd_r + over_r, around, d_z]
    fine_free = free_2 - n * n * over_r @ over_r
    decay = -carried + resistance * fine_free + GRAIN * table["h"] ** 5 * fine_free @ fine_free @ fine_free

    rows = []
    for i, gradient in enumerate((free_r, around, free_z)):
        rows.append([thick[i][j] + fine[i][j] + turning[i][j] - (carried + slow if i == j else none) for j in range(3)]
                    + [light @ (bend[i][j] + press[i][j]) for j in range(3)] + [-light @ gradient, light @ diag(speed ** 2 / r) if i == 0 else none])
    for i in range(3):
        rows.append([push[i][j] for j in range(3)] + [drift[i][j] + poor[i][j] + fine[i][j] for j in range(3)] + [none, none])
    rows.append([-diag(slopes["p"][j]) - GAMMA * diag(p) @ diverge[j] for j in range(3)] + [none] * 3 + [decay, none])
    rows.append([-diag(slopes["density"][j]) - diag(density) @ diverge[j] for j in range(3)] + [none] * 4 + [decay])
    metal = np.clip((table["flux"].ravel() / -table["flux"].min() - SHELL) / 0.03 + 0.5, 0, 1)
    held = -2 * sp.identity(size)       # nothing moves in the metal, and no field gets in
    within = [[held if i == j else none for j in range(8)] for i in range(8)]
    metal = np.tile(metal, 8)
    return (sp.diags(1 - metal) @ sp.bmat(rows, format="csr") + sp.diags(metal) @ sp.bmat(within, format="csr")).tocsc()


# viscosity, resistance and the resistance outside. Waves deep in the ring need a good conductor to show, the tilt grows faster in a poor one.
# The friction of "" hides triangles of the core that grow in 3D; " thin" shows them, from 80 cells on.
GASES = {"": (1e-5, 5e-6, 0.005), " thin": (1e-6, 1e-6, 0.005), " torn": (1e-4, 3e-4, 0.005)}


def modes(table, n, near, gas="", count=5, floor=-0.06):
    """Growth + i turning of the deformations nearest to the complex number `near`, each with its state."""
    m = matrix(table, n, *GASES[gas])
    solver = factor(m - near * sp.identity(m.shape[0], dtype=complex, format="csc"))
    values, states = sla.eigs(sla.LinearOperator(m.shape, solver.solve, dtype=complex), k=count, which="LM", tol=1e-3, ncv=14, v0=np.ones(m.shape[0], complex))
    values = near + 1 / values
    return [(complex(values[i]), states[:, i]) for i in np.flatnonzero(values.real > floor)]


def mirror(table, n, gas, value, state):
    """The left vector of a deformation. It gives the change of its growth for any small change of the ring: left^H (new matrix - matrix) state."""
    m = matrix(table, n, *GASES[gas])
    solver, left = factor(m - (value + 1e-4) * sp.identity(m.shape[0], dtype=complex, format="csc")), state
    for _ in range(4):
        left = solver.solve(left, "H")
        left /= np.linalg.norm(left)
    return left / np.conj(np.vdot(left, state))


def places(table, n):
    """Where to look so that nothing is missed: a deformation may turn at any speed up to that of the plasma, n times over."""
    top = -1.15 * n * (table["speed"] / table["r"][:, None]).min()
    count = int(np.ceil(top / 0.5))
    return [0.35 + 1j * (i + 0.5) * top / count for i in range(count)]


def growth(table, n, gas=""):
    """Of the fastest deformation with n waves around the axis, at any speed."""
    return max((found[0] for near in places(table, n) for found in modes(table, n, near, gas, floor=-np.inf)), key=lambda w: w.real)
