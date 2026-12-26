from hamming.ripples import LAYERS, growth, surfaces
from hamming.steady_ring import STEADY, SteadyRing


def test_pressure_drives_ripples_and_a_faster_core_calms_them():
    surface = surfaces(SteadyRing(STEADY, 48))[len(LAYERS) * 2 // 3]
    assert growth({**surface, "heat_slope": 0.0}, 0.0) < 0.01
    rigid = growth(surface, -0.75)
    assert rigid > 0.2
    assert growth(surface, -0.75, -0.8) < rigid / 2
