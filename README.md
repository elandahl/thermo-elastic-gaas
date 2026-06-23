# Thermo-Elastic GaAs

Python package extracted from the `thermo_elastic_GaAs.ipynb` notebook. Simulates femtosecond laser heating of a Cr film on a GaAs substrate, computes elastic displacement and strain, then calculates the XRD rocking curve.

## Pipeline

```
Laser pulse → Two-temperature model (Cr) → Elastic wave propagation
→ Strain profile → Dynamical XRD (GaAs) → Detector convolution → Plots
```

## Setup

```bash
cd ~/Projects/thermo-elastic-gaas
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Run

```bash
# Full simulation (~1.2M time steps; may take several minutes on first run due to Numba JIT)
python scripts/run.py --no-show --output results/figure.png

# Or via console script
thermo-elastic-gaas --no-show --output results/figure.png

# Shorter test run
python scripts/run.py --t-max 1e-12 --no-show
```

## Use as a library

```python
from thermo_elastic import SimulationConfig, run_simulation
from thermo_elastic.plotting import plot_results

result = run_simulation(SimulationConfig())
plot_results(result, save_path="results/figure.png", show=False)
```

## Project layout

```
src/thermo_elastic/
  thermal.py    # TTM + elastic wave solver
  xrd.py        # Dynamical diffraction + detector convolution
  pipeline.py   # End-to-end orchestration
  config.py     # Simulation and detector parameters
  plotting.py   # Three-panel figure
scripts/run.py  # CLI entry point
tests/          # Smoke tests
```

## Source notebook

The original notebook lives at `~/Projects/thermo_elastic_GaAs.ipynb`.
