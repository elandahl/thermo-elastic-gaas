"""Simulation and detector configuration."""

from dataclasses import dataclass


@dataclass
class SimulationConfig:
    """Parameters for the thermal-elastic simulation."""

    t_max: float = 300e-12
    L_film: float = 180e-9
    L_sub: float = 1800e-9
    dz: float = 1e-9

    G: float = 42e16
    R_ps: float = 5e-8
    k_e_factor: float = 10.0
    k_s_factor: float = 0.4
    J: float = 50.0
    cr_density_factor: float = 0.85
    cr_v_factor: float = 1.0

    xrd_angle_min: float = 25.98
    xrd_angle_max: float = 26.08
    xrd_n_points: int = 100
    strain_eps: float = 1e-6

    @property
    def L_tot(self) -> float:
        return self.L_film + self.L_sub

    @property
    def n_total(self) -> int:
        return int(self.L_tot / self.dz)

    @property
    def n_bin_film(self) -> int:
        return int(self.L_film / self.dz)


@dataclass
class DetectorConfig:
    """Instrument resolution convolution parameters."""

    a1: float = 0.418772
    a2: float = 0.038453
    a3: float = 0.522
    cen1: float = 0.00135
    cen2: float = 0.0070e-2
    cen3: float = -0.7938e-3
    cen4: float = -4.6038e-3
    p1: float = 1.33e-3
    p2: float = 6.0094e-3
    p3: float = 1.60414e-3
    p4: float = 1.50414e-3
