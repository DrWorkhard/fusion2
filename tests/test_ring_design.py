import numpy as np

from hamming.designed_ring import DesignedRing
from hamming.ring_design import RING, balance, held, pitch, rim, round_part, spin_of
from hamming.ring_growth import growth
from hamming.ripples import growth as ripple_growth
from hamming.ripples import surfaces


def test_ring_is_balanced_on_every_grid_and_in_3d():
    coarse, table = balance(RING, 40), balance(RING, 56)
    assert abs(rim(coarse) - rim(table)) < 0.002
    np.testing.assert_allclose(pitch(coarse, [0.2, 0.5, 0.8]), pitch(table, [0.2, 0.5, 0.8]), rtol=0.03)
    share, motion = held(table)
    assert 0.35 < share < 0.42 and 0.2 < motion < 0.3
    ring = DesignedRing(RING, 40)
    levels, turns = ring.pitch()
    np.testing.assert_allclose(turns.reshape(4, -1).mean(1), pitch(table, levels).reshape(4, -1).mean(1), rtol=0.05)
    before = ring.measure()["net"]
    while ring.time < 2 - 1e-6:
        ring.step()
    np.testing.assert_allclose(ring.measure()["net"], before, rtol=0.1)


def test_spin_calms_the_ring():
    """With half the spin it tilts, and without any the pressure drives ripples."""
    calm, tilting = balance(RING, 32), balance({**RING, "spin": [s / 2 for s in RING["spin"]]}, 32)
    assert growth(calm, 1).real < 0.06 < 0.09 < growth(tilting, 1).real
    layer = surfaces(round_part(balance(RING)))[24]
    assert ripple_growth(layer, float(spin_of(RING, layer["depth"]))) < 0.05 < 0.15 < ripple_growth(layer, 0.0)
