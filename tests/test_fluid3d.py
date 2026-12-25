"""The 3D fluid code against a wave with a known frequency."""
import numpy as np
import pytest

pytest.importorskip("mlx.core")
from hamming.fluid3d import Box, cell_field, conserved, pressure, run  # noqa: E402


def test_twist_wave_between_two_plates():
    """A twist of a straight field, tied to both end plates one length apart, returns after two Alfven times."""
    box = Box(12, 12, 1 / 12)
    x, y, z = box.cells
    b = np.zeros((3, 13, 13, 13))
    b[2] = 1
    shape = np.exp(-(x ** 2 + y ** 2) / 0.05) * np.cos(np.pi * z)
    one = np.ones(box.shape)
    u = conserved(one, 0.1 * np.stack([-y * shape, x * shape, 0 * x]), one, b)
    twist = [((x * u[2] - y * u[1]) * shape).sum()]
    ub, bb = u[None], b[None]
    for _ in range(4):
        ub, bb = run(ub, bb, 0 * box.sink[None], [box.h], 0.5)
        twist.append(((x * ub[0, 2] - y * ub[0, 1]) * shape).sum())
    twist = np.array(twist) / twist[0]
    np.testing.assert_allclose(twist[[1, 3]], 0, atol=0.1)
    assert twist[2] < -0.7 and twist[4] > 0.5   # the coarse grid damps the wave
    assert abs(ub[0, 0].mean() - 1) < 1e-4 and pressure(ub[0], bb[0]).min() > 0.9
    source = np.diff(bb[0, 0][:, :-1, :-1], axis=0) + np.diff(bb[0, 1][:-1, :, :-1], axis=1) + np.diff(bb[0, 2][:-1, :-1, :], axis=2)
    assert abs(source).max() < 1e-5 and abs(cell_field(bb[0])[2] - 1).max() < 0.1
