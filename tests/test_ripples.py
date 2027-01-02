import numpy as np

from hamming.ripples import LAYERS, follow, frozen, growth, round_part, surfaces
from hamming.steady_ring import STEADY, SteadyRing


def test_pressure_drives_ripples_and_a_faster_core_calms_them():
    surface = surfaces(round_part(SteadyRing(STEADY, 48)))[len(LAYERS) * 2 // 3]
    assert growth({**surface, "heat_slope": 0.0}, 0.0) < 0.01
    still, turning = growth(surface, 0.0), growth(surface, -0.2)
    assert still > 0.2
    np.testing.assert_allclose(frozen(surface, -0.3, 0), follow(surface, -0.3, 0), rtol=0.05)      # eigenvalue and simulation in time agree
    assert growth(surface, -0.2, -0.8) < turning / 2
    even_temperature = {**surface, "density_slope": surface["density"] * surface["heat_slope"] / surface["heat"]}
    assert growth(even_temperature, -0.75) > 2 * still        # the spin throws the dense core outwards
