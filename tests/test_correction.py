"""Physics checks on the reference design. The expected values come from the first study of December 2026."""
import numpy as np
import pytest

from hamming.boozer_check import boozer_symmetry_error
from hamming.correction import Corrector
from hamming.errors import imprecise_build, survey
from hamming.field import MU0, field
from hamming.geometry import correction_loops
from hamming.power_balance import operating_point
from hamming.symmetry import HELD_OUT_SURFACES, symmetry_error


@pytest.fixture(scope="module")
def corrector():
    return Corrector()


@pytest.fixture(scope="module")
def surveyed(corrector):
    return survey(imprecise_build(corrector.design, 0.003, 0.25, seed=100), corrector.design)


@pytest.fixture(scope="module")
def settings(corrector, surveyed):
    return corrector.aimed(surveyed, np.random.default_rng(0))


def test_field_at_centre_of_a_loop():
    loop = correction_loops().points[:1], correction_loops().tangents[:1]
    b = field(loop[0].mean(1), *loop, np.array([1.0]))
    assert np.linalg.norm(b) == pytest.approx(MU0 / (2 * 0.06), rel=1e-6)


def test_perfect_coils_are_nearly_symmetric(corrector):
    assert symmetry_error(corrector.amplitudes(corrector.design)) == pytest.approx(1.62e-4, rel=0.02)


def test_survey_undoes_rigid_displacement(corrector):
    from hamming.correction import move

    moves = np.random.default_rng(0).normal(scale=0.01, size=(corrector.n_main, 6))
    restored = survey(move(corrector.design, moves), corrector.design)
    np.testing.assert_allclose(restored.points, corrector.design.points, atol=1e-12)


def test_aimed_correction_repairs_harmful_modes(corrector, surveyed, settings):
    assert symmetry_error(corrector.amplitudes(surveyed)) == pytest.approx(1.35e-3, rel=0.02)
    assert symmetry_error(corrector.amplitudes(surveyed, settings)) == pytest.approx(3.25e-4, rel=0.1)


def test_aimed_correction_helps_on_held_out_surfaces(corrector, surveyed, settings):
    before = symmetry_error(corrector.amplitudes(surveyed, surfaces=HELD_OUT_SURFACES))
    after = symmetry_error(corrector.amplitudes(surveyed, settings, surfaces=HELD_OUT_SURFACES))
    assert after < 0.5 * before


def test_independent_method_confirms_the_correction(corrector, surveyed, settings):
    main = surveyed.with_currents(surveyed.currents * (1 + settings[:corrector.n_main]))
    loops = corrector.loops.with_currents(settings[corrector.n_main:] * corrector.loop_unit)
    traced = symmetry_error(corrector.amplitudes(surveyed, settings))
    assert boozer_symmetry_error(main, loops) == pytest.approx(traced, rel=0.1)
    assert boozer_symmetry_error(corrector.design) == pytest.approx(1.5e-4, rel=0.02)


def test_power_balance_matches_earlier_helios_estimate():
    point = operating_point(8, 8 / 4.5, 6, temperature=14, density=2.0, iota=0.5)
    assert point["fusion_mw"] == pytest.approx(509, rel=0.01)
    assert point["h_factor"] == pytest.approx(1.64, rel=0.01)
    assert point["sudo_ratio"] == pytest.approx(1.39, rel=0.01)
