# Thermo-Elastic GaAs

Python package extracted from the `thermo_elastic_GaAs.ipynb` notebook. Simulates femtosecond laser heating of a Cr film on a GaAs substrate, computes elastic displacement and strain, then calculates the XRD rocking curve.

## For collaborators

**Full setup, usage, and expected output:** see **[docs/GUIDE.md](docs/GUIDE.md)**

Quick start:

```bash
git clone https://github.com/elandahl/thermo-elastic-gaas.git
cd thermo-elastic-gaas
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
python scripts/run.py --no-show --output results/figure.png
```

Compare your figure to the reference output in [`docs/images/expected_output.png`](docs/images/expected_output.png). With default parameters you should see `n_iter = 1200000` and elastic wave reach **1417.95 nm** printed to the console.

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
docs/GUIDE.md   # Collaborator guide (setup, physics, expected output)
```

## Documentation

- **[Collaborator guide](docs/GUIDE.md)** — download, setup, run instructions, physics overview, and reference output
- **[Reference metrics](docs/reference_outputs.json)** — numeric values to verify a correct run

## Source notebook

The original notebook lives at `~/Projects/thermo_elastic_GaAs.ipynb`.
