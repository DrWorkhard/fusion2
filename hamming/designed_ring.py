"""A ring drawn on (r, z) by ring_design, put into the 3D simulation and held there at its own profiles of pressure, spin and pitch."""
import numpy as np
from scipy.ndimage import binary_dilation
from scipy.interpolate import RegularGridInterpolator

from hamming import ring_design
from hamming.fluid3d import cell_field, conserved
from hamming.ring_design import WALL
from hamming.ring_growth import SHELL
from hamming.spinning_ring import FLOOR
from hamming.steady_ring import STEADY, SteadyRing


class DesignedRing(SteadyRing):
    def __init__(self, ring, cells, fine=64):
        table = ring_design.balance(ring, fine)
        if table is None:
            raise ValueError("no equilibrium")
        layers = 2 * round(table["top"] / (2 * WALL / (cells - 2)))
        super().__init__({**STEADY, "height": layers / cells + 1e-6}, cells)      # for the can; its plasma is replaced
        self.ring, box = ring, self.box
        h, r, z = table["h"], table["r"], table["z"] * layers * box.h / 2 / table["top"]      # stretched to whole cells

        def on_cells(f):
            at = RegularGridInterpolator((r, z), f, bounds_error=False, fill_value=None)
            return at((np.clip(self.r, r[0], r[-1]), np.broadcast_to(np.clip(box.cells[2], z[0], z[-1]), self.r.shape)))
        flux = np.pad(table["flux"], 1)
        flux[-1, 1:-1], flux[1:-1, 0], flux[1:-1, -1] = table["side"], table["lid"], table["lid"]
        flux[-1, [0, -1]] = table["side"][0]
        r_wall, z_wall = np.concatenate([[0], r, [WALL]]), np.concatenate([[-layers * box.h / 2], z, [layers * box.h / 2]])
        flux[1:] /= r_wall[1:, None] ** 2       # smooth on the axis
        flux[0] = flux[1]
        across = RegularGridInterpolator((r_wall, z_wall), flux, method="cubic")
        stream = np.concatenate([np.cumsum(table["toroidal"][::-1] * h, 0)[::-1], np.zeros((1, len(z)))])
        around = RegularGridInterpolator((np.arange(fine + 1) * h, z), stream, bounds_error=False, fill_value=0)
        potential = []
        for c in range(3):
            x, y, up = box.edges(c)
            far = np.hypot(x, y)
            if c < 2:
                potential.append(across((np.minimum(far, WALL), np.clip(np.broadcast_to(up, far.shape), z_wall[0], z_wall[-1]))) * (-y if c == 0 else x))
            else:
                potential.append(around((far, np.broadcast_to(np.clip(up, z[0], z[-1]), far.shape))) * (far < 1.04))
        self.b = box.curl(potential)
        x, y, up = box.cells
        outside = on_cells(table["flux"]) / -table["flux"].min()
        shell = (outside > SHELL) & (box.sink >= 0)         # follows the field; plasma that touches it is absorbed
        box.sink[binary_dilation(shell) & ~shell & (outside > 0.03) & (box.sink == 0)] = 5.0
        box.sink[shell] = -50.0
        spin = on_cells(table["speed"] / r[:, None]) * (box.sink == 0)
        self.u = conserved(np.maximum(on_cells(table["density"]), 0.05), np.stack([-y * spin, x * spin, 0 * x]),
                           np.maximum(on_cells(table["pressure"]), FLOOR), self.b)
        self.start = self.measure()
        self.b0 = abs(cell_field(self.b)[2][self.room & (box.to_wall < 0.15) & (abs(up) < 0.2)].mean())

        depth, volume = table["depth"], table["volume"]
        self.depths = np.array([0, 0.05, *np.arange(0.1, 1.01, 0.1)])
        near = [np.maximum(1 - abs(depth - d) / 0.05, 0) * volume * (depth > 1e-3) for d in self.depths]
        self.profile = [np.average(table["pressure"], weights=w) for w in near]
        inside = np.clip((depth - 0.02) / 0.06, 0, 1) * volume
        self.held = dict(mass=(inside * table["density"]).sum(), heat=(inside * table["pressure"]).sum(), flux=self._poloidal_flux().min())
        self.pitch_at_start = self.pitch()

    def wanted_spin(self, depth):
        def spin(d):
            return ring_design.spin_of(self.ring, d)
        return spin(depth), (spin(depth + 0.04) - spin(depth - 0.04)) / 0.08

    def wanted_pitch(self, levels):
        depths, pitch = self.pitch_at_start
        return np.interp(levels, depths, np.convolve(np.pad(pitch, 2, mode="edge"), np.ones(5) / 5, "valid"))
