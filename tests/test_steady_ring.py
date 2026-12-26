import numpy as np
import pytest

from hamming.steady_ring import COILS, EVERY, POLOIDAL, STEADY, STEP, Controller, SteadyRing


@pytest.mark.parametrize("faster", (-0.3, 0, 0.3))
def test_controller_learns_from_responses_and_stops_a_growing_mode(faster):
    """A mode that grows and turns, seen and pushed only through the wall; it may turn faster or slower than taught."""
    turn = np.exp((0.1 - 1.5j) * EVERY * STEP)
    hit, seen = np.array([0.05, 0.02j, 0.02, 0.01]), np.array([1, 0.5, 0.2j, 0, 0.3, 1, 0.5])
    grown = turn ** np.arange(160)
    controller = Controller([h * grown[:, None] * seen for h in hit], order=3)
    turn *= np.exp(1j * faster * EVERY * STEP)
    x, peak = 0.01, 0
    for _ in range(1000):
        x = turn * (x + hit[:2] @ controller.act(x * seen[:5]))
        peak = max(peak, abs(x))
    assert peak < 0.05 and abs(x) < 1e-3


def test_ring_is_held_and_coils_and_symmetry_do_what_they_say():
    ring = SteadyRing(STEADY, 30)
    before = ring.start
    while ring.time < 5 - 1e-6:
        ring.step()
    now = ring.measure()
    np.testing.assert_allclose(now["heat"], STEADY["heat"] * before["heat"], rtol=0.1)
    np.testing.assert_allclose(now["mass"], STEADY["mass"], rtol=0.1)
    np.testing.assert_allclose(ring._poloidal_flux().min(), POLOIDAL * ring.poloidal, rtol=0.02)
    _, pitch = ring.pitch()
    assert pitch[-1] > 1.2 * pitch[3]
    ring.make_round()
    assert max(np.array(ring.measure()["modes"])[[0, 1, 2, 4]]) < 1e-6
    for kind in COILS:
        assert abs(ring.probes(kind)).max() < 1e-6
        ring.push(COILS[kind][0], 0.1 + 0j)
    for _ in range(8):
        ring.step()
    for kind in COILS:
        assert abs(ring.probes(kind)).max() > 1e-4
