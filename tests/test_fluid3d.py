"""The 3D fluid code against a wave with a known frequency and the known tilt of tall plasma rings."""
import numpy as np

from hamming.fluid3d import Box, cell_field, conserved, pressure, run
from hamming.spinning_ring import CALM, SpinningRing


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
    ub, bb = u, b
    for _ in range(4):
        ub, bb = run(ub, bb, 0 * box.sink, box.h, 0.5)
        twist.append(((x * ub[2] - y * ub[1]) * shape).sum())
    twist = np.array(twist) / twist[0]
    np.testing.assert_allclose(twist[[1, 3]], 0, atol=0.1)
    assert twist[2] < -0.7 and twist[4] > 0.5   # the coarse grid damps the wave
    assert abs(ub[0].mean() - 1) < 1e-4 and pressure(ub, bb).min() > 0.9
    source = np.diff(bb[0][:, :-1, :-1], axis=0) + np.diff(bb[1][:-1, :, :-1], axis=1) + np.diff(bb[2][:-1, :-1, :], axis=2)
    assert abs(source).max() < 1e-5 and abs(cell_field(bb)[2] - 1).max() < 0.1


def test_field_leaks_out_of_resistive_metal():
    """The slowest field pattern in a cube of solid metal inside a perfect shell decays at the rate 2 pi^2 eta."""
    box = Box(24, 24, 1 / 24)
    x, _, z = box.edges(1)
    pattern = 0.1 * np.cos(np.pi * x) * np.cos(np.pi * z)
    b = box.curl([0 * box.edges(0)[0], pattern, 0 * box.edges(2)[0]])
    one = np.ones(box.shape)
    start = conserved(one, 0 * np.stack([one] * 3), one, b)
    _, after = run(start, b, 0 * one - 50, box.h, 1.0, eta=0.04 * one)
    np.testing.assert_allclose((after * b).sum() / (b * b).sum(), np.exp(-0.04 * 2 * np.pi ** 2), rtol=0.01)
    _, after = run(start, b, 0 * one - 50, box.h, 1.0, eta=0.04 * one, held=b)
    np.testing.assert_allclose(after, b, atol=1e-6)


def test_tall_spheromak_tilts_and_flat_one_does_not():
    spheromak = dict(CALM, twist=0.95, p_edge=2, p_hollow=0, f_edge=1, f_hollow=0, wall=1.2, length=0.35, rotation=0, density=1)
    trapped = []
    for height in (0.5, 0.75):
        ring = SpinningRing(dict(spheromak, height=height), 34)
        trapped.append(ring.score(ring.advance(7))[0])
    assert trapped[0] > 0.75 and trapped[1] < 0.1


def test_metal_inside_the_box_acts_like_its_edge():
    """Field lines enter the end plates; no energy may pass there."""
    edge, inside = [SpinningRing(CALM, 28, wall_time=t).advance(4, drive=1.3) for t in (None, 1e6)]
    for quantity in ("heat", "motion", "trapped"):
        np.testing.assert_allclose(inside[quantity], edge[quantity], rtol=0.03)
