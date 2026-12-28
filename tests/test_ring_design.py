import numpy as np

from hamming.designed_ring import DesignedRing
from hamming.ring_design import RING, balance, edge_share, held, pitch, rim
from hamming.ring_growth import GASES, growth, matrix, mirror, modes
from hamming.ring_search import pack, ripples, unpack


def test_ring_is_balanced_on_every_grid_and_in_3d():
    coarse, table = balance(RING, 40), balance(RING, 56)
    assert abs(rim(coarse) - rim(table)) < 0.002
    np.testing.assert_allclose(pitch(coarse, [0.2, 0.5, 0.8]), pitch(table, [0.2, 0.5, 0.8]), rtol=0.03)
    share, motion = held(table)
    assert 0.39 < share < 0.44 and 0.2 < motion < 0.24 and edge_share(RING) < 0.3
    ring = DesignedRing(RING, 40)
    levels, turns = ring.pitch()
    np.testing.assert_allclose(turns.reshape(4, -1).mean(1), pitch(table, levels).reshape(4, -1).mean(1), rtol=0.12)
    before = ring.measure()["net"]
    while ring.time < 2 - 1e-6:
        ring.step()
    np.testing.assert_allclose(ring.measure()["net"], before, rtol=0.1)


def test_ring_is_calm_until_its_edge_is_cold():
    cold = {**RING, "pressure": [0.01, 0.02, *RING["pressure"][2:]]}
    assert growth(balance(RING), 1, " torn").real < 0.05      # coarser grids make the ring tilt
    calm, rippling = ripples(RING, balance(RING)), ripples(cold, balance(cold))
    assert calm[7:].max() < 0.01 < 0.1 < rippling[7:].max()       # deeper than a fifth
    assert calm.max() < 0.2


def test_left_vectors_predict_how_growth_changes():
    table, other = balance(RING, 32), balance({**RING, "field": 1.003 * RING["field"]}, 32)
    growth_before, state = max(modes(table, 2, 0.1 + 1.8j, floor=-1), key=lambda found: found[0].real)
    left = mirror(table, 2, "", growth_before, state)
    predicted = np.vdot(left, (matrix(other, 2, *GASES[""]) - matrix(table, 2, *GASES[""])) @ state)
    after = min((w for w, _ in modes(other, 2, growth_before + 0.02, floor=-1)), key=lambda w: abs(w - growth_before))
    np.testing.assert_allclose((after - growth_before).real, predicted.real, rtol=0.1)
    allowed = unpack(pack(RING))
    np.testing.assert_allclose(pack(unpack(pack(allowed))), pack(allowed))
