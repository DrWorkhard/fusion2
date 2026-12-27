import numpy as np

from hamming.designed_ring import DesignedRing
from hamming.ring_design import RING, balance, edge_share, held, pitch, rim
from hamming.ring_growth import GASES, growth, matrix, modes
from hamming.ring_search import pack, ripples, unpack


def test_ring_is_balanced_on_every_grid_and_in_3d():
    coarse, table = balance(RING, 40), balance(RING, 56)
    assert abs(rim(coarse) - rim(table)) < 0.002
    np.testing.assert_allclose(pitch(coarse, [0.2, 0.5, 0.8]), pitch(table, [0.2, 0.5, 0.8]), rtol=0.03)
    share, motion = held(table)
    assert 0.4 < share < 0.46 and 0.2 < motion < 0.26 and edge_share(RING) < 0.41
    ring = DesignedRing(RING, 40)
    levels, turns = ring.pitch()
    np.testing.assert_allclose(turns.reshape(4, -1).mean(1), pitch(table, levels).reshape(4, -1).mean(1), rtol=0.08)
    before = ring.measure()["net"]
    while ring.time < 2 - 1e-6:
        ring.step()
    np.testing.assert_allclose(ring.measure()["net"], before, rtol=0.1)


def test_ring_is_calm_while_it_spins():
    """Without spin the pressure drives ripples."""
    still = {**RING, "spin": [0.001 * s for s in RING["spin"]]}
    assert growth(balance(RING), 1, " torn").real < 0.02      # coarser grids make the ring tilt
    assert ripples(RING, balance(RING)).max() < 0.01 < 0.1 < ripples(still, balance(still)).max()


def test_left_vectors_predict_how_growth_changes():
    table, other = balance(RING, 32), balance({**RING, "field": 1.002 * RING["field"]}, 32)
    growth_before, state, left = max(modes(table, 2, 0.1 + 1.8j, floor=-1, mirrored=True), key=lambda found: found[0].real)
    predicted = np.vdot(left, (matrix(other, 2, *GASES[""]) - matrix(table, 2, *GASES[""])) @ state)
    after = min((w for w, _, _ in modes(other, 2, growth_before + 0.02, floor=-1)), key=lambda w: abs(w - growth_before))
    np.testing.assert_allclose(after - growth_before, predicted, rtol=0.1)
    np.testing.assert_allclose(pack(unpack(pack(RING))), pack(RING))
