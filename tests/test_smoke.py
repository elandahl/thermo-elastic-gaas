"""Smoke tests with reduced simulation time."""

from thermo_elastic.config import SimulationConfig
from thermo_elastic.pipeline import run_simulation


def test_pipeline_runs_with_short_simulation():
    config = SimulationConfig(t_max=1e-12, xrd_n_points=10)
    result = run_simulation(config=config, verbose=False)

    assert result.displacement.shape == result.z.shape
    assert result.strain.shape == result.z.shape
    assert len(result.xrd_angle_deg) == 10
    assert len(result.xrd_intensity) == 10
    assert result.n_iter > 0
