"""Thermoelastic simulation and XRD for Cr/GaAs heterostructures."""

from thermo_elastic.config import DetectorConfig, SimulationConfig
from thermo_elastic.models import SimulationResult
from thermo_elastic.pipeline import run_simulation
from thermo_elastic.presets import get_preset, list_presets

__all__ = [
    "DetectorConfig",
    "SimulationConfig",
    "SimulationResult",
    "get_preset",
    "list_presets",
    "run_simulation",
]
