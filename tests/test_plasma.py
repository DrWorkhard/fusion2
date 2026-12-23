"""Hot plasma in the field of the own 8-coil design."""
import numpy as np
import pytest

from hamming.alphas import AlphaTracer
from hamming.designs import load_design
from hamming.plasma import Plasma

FLUX, PRESSURE = 45.9, 3e5


@pytest.fixture(scope="module")
def tracer():
    boundary, nfp, coils = load_design("hot8")
    return AlphaTracer(boundary, nfp, coils, particles=100)


@pytest.fixture(scope="module")
def cold(tracer):
    return Plasma(tracer, load_design("hot8")[2], FLUX).solve(0, iterations=0)


def test_vacuum_twist_matches_published_design():
    boundary, nfp, coils = load_design("quasr_0890088")
    plasma = Plasma(AlphaTracer(boundary, nfp, coils, particles=10), coils, FLUX).solve(0, iterations=0)
    np.testing.assert_allclose(plasma.iota, 0.7, atol=0.01)
    assert plasma.symmetry_error[:-1].max() < 0.002  # this flux reaches slightly beyond the published edge


def test_pressure_shifts_the_axis_like_vmec(tracer, cold):
    """Free-boundary VMEC++ at mpol = 8: beta 1.09 %, axis shifted by 0.15 m, well deeper by 2.8 %."""
    plasma = Plasma(tracer, load_design("hot8")[2], FLUX).solve(PRESSURE, iterations=8, ramp=3, bootstrap=False)
    assert plasma.beta == pytest.approx(0.0109, rel=0.02)
    assert plasma.axis - cold.axis == pytest.approx(0.15, rel=0.25)
    assert plasma.well - cold.well == pytest.approx(0.028, rel=0.25)


def test_design_is_better_hot_than_cold(tracer, cold):
    plasma = Plasma(tracer, load_design("hot8")[2], FLUX).solve(PRESSURE, iterations=9)
    assert 0.9e6 < plasma.current < 1.2e6
    assert plasma.iota[-1] > cold.iota[-1] + 0.05  # the bootstrap current adds twist
    assert plasma.symmetry_error[-1] < 0.005 < cold.symmetry_error[-1]
    tracer.launch(plasma.grid)
    assert np.isfinite(tracer.follow(plasma.grid, duration=0.002)).mean() <= 0.02
