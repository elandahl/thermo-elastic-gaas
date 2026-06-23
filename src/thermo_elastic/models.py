"""Result containers."""

from dataclasses import dataclass

import numpy as np


@dataclass
class SimulationResult:
    """Output of the full thermoelastic + XRD pipeline."""

    z: np.ndarray
    displacement: np.ndarray
    strain: np.ndarray
    T_e: np.ndarray
    T_p: np.ndarray
    T_s: np.ndarray
    xrd_angle_deg: np.ndarray
    xrd_intensity: np.ndarray
    n_iter: int
    elastic_wave_reach_nm: float
