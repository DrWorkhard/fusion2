"""Alpha tracing on a published quasi-axisymmetric design with 8 coils."""
import numpy as np
import pytest

from hamming.alphas import B, SPEED, AlphaTracer
from hamming.designs import load_design
from hamming.errors import imprecise_build, survey
from hamming.field import field


@pytest.fixture(scope="module")
def coils():
    return load_design("quasr_0890088")[2]


@pytest.fixture(scope="module")
def tracer(coils):
    boundary, nfp, _ = load_design("quasr_0890088")
    return AlphaTracer(boundary, nfp, coils, particles=100)


def test_grid_matches_biot_savart(tracer, coils):
    inside = np.flatnonzero(tracer.edge.ravel() < 0)[::5001]
    exact = np.linalg.norm(field(tracer.nodes[:, inside].T.astype(float), *coils.parts()), axis=1)
    np.testing.assert_allclose(tracer.design_grid[..., B].ravel()[inside], exact, rtol=1e-5)


def test_alphas_are_born_with_full_energy(tracer):
    strength = (SPEED**2 - tracer.start[:, 3] ** 2) / (2 * tracer.mu)
    assert 5 < strength.min() and strength.max() < 7


def test_perfect_coils_confine_all_alphas(tracer):
    assert not np.isfinite(tracer.loss_times(duration=0.002)).any()


def test_large_coil_errors_cause_losses(tracer, coils):
    build = survey(imprecise_build(coils, 0.3, 0.25, seed=0), coils)
    assert np.isfinite(tracer.loss_times(build, duration=0.002)).mean() > 0.1
