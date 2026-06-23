"""End-to-end simulation pipeline."""

import numpy as np

from thermo_elastic.config import DetectorConfig, SimulationConfig
from thermo_elastic.models import SimulationResult
from thermo_elastic.thermal import simulation_diagnostics, solver
from thermo_elastic.xrd import (
    M_TO_ANGSTROM,
    apply_detector_resolution,
    detector_params_from_config,
    xrd_slab_gaas,
)


def run_simulation(
    config: SimulationConfig | None = None,
    detector: DetectorConfig | None = None,
    verbose: bool = True,
) -> SimulationResult:
    """Run thermal-elastic simulation and compute XRD rocking curve."""
    config = config or SimulationConfig()
    detector = detector or DetectorConfig()

    z = np.linspace(0, config.L_tot, config.n_total)

    displacement, t_e, t_p, t_s, n_iter, dt = solver(
        config.G,
        config.R_ps,
        config.k_e_factor,
        config.k_s_factor,
        config.J,
        config.cr_density_factor,
        config.cr_v_factor,
        config.L_film,
        config.L_sub,
        config.dz,
        config.t_max,
    )

    elastic_wave_reach_nm = simulation_diagnostics(config.dz, config.t_max, n_iter, dt)

    if verbose:
        print("Info")
        print("t_max = ", config.t_max)
        print("n_iter =", n_iter)
        print("Elastic wave can reach to.. ", elastic_wave_reach_nm, "(nm)")

    strain = np.gradient(displacement, z)

    th_xrd = np.linspace(
        config.xrd_angle_min, config.xrd_angle_max, config.xrd_n_points
    )
    rad_xrd = th_xrd * np.pi / 180

    intensity = xrd_slab_gaas(
        th_xrd,
        strain[config.n_bin_film :],
        config.dz * M_TO_ANGSTROM,
        config.strain_eps,
    )

    intensity = apply_detector_resolution(
        rad_xrd, detector_params_from_config(detector), intensity
    )
    intensity = np.log10(intensity)

    return SimulationResult(
        z=z,
        displacement=displacement,
        strain=strain,
        T_e=t_e,
        T_p=t_p,
        T_s=t_s,
        xrd_angle_deg=th_xrd,
        xrd_intensity=intensity,
        n_iter=n_iter,
        elastic_wave_reach_nm=elastic_wave_reach_nm,
    )
