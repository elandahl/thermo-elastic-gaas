# Thermo-Elastic GaAs — Collaborator Guide

This document explains what the code does, how to run it, and what output you should expect.

## What this code is

This repository simulates **femtosecond laser excitation** of a **chromium (Cr) thin film** on a **gallium arsenide (GaAs) substrate**, then predicts the **X-ray diffraction (XRD) rocking curve** that would be measured from the resulting strain profile.

It is a Python port of the original Jupyter notebook (`thermo_elastic_GaAs.ipynb`). The package and notebook produce **identical results** when run with default parameters.

### Physical model (in order)

1. **Laser heating** — A 50 fs, 800 nm pulse deposits energy in the Cr film via an exponential absorption profile with a Gaussian temporal envelope.

2. **Two-temperature model (TTM)** — In the Cr film, electron and phonon subsystems exchange energy and diffuse heat separately. GaAs is treated as a single-temperature thermal conductor.

3. **Elastic wave propagation** — Thermal expansion drives acoustic displacement in both Cr and GaAs. Waves propagate through the substrate and reflect at boundaries. Displacement is continuous at the Cr/GaAs interface.

4. **Strain** — Computed as the spatial gradient of displacement along the depth axis.

5. **Dynamical XRD** — Takagi–Taupin theory for GaAs (004 reflection, 10 keV X-rays) using the depth-dependent strain profile in the substrate.

6. **Detector convolution** — The simulated rocking curve is convolved with an instrument-resolution function (multi-Gaussian model).

### Default sample geometry

| Parameter | Value |
|-----------|-------|
| Cr film thickness | 180 nm |
| GaAs substrate thickness | 1800 nm |
| Spatial grid step | 1 nm |
| Simulation end time | 300 ps |
| Laser fluence | 50 J/m² |

---

## Getting the code

Clone the repository from GitHub:

```bash
git clone https://github.com/elandahl/thermo-elastic-gaas.git
cd thermo-elastic-gaas
```

### Requirements

- Python 3.10 or newer
- macOS, Linux, or Windows with a C compiler (needed by Numba on first run)

---

## Setup

Create a virtual environment and install the package in editable mode:

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

This installs `numpy`, `matplotlib`, `numba`, `scipy`, and dev tools (`pytest`, `nbformat`).

---

## Running the simulation

### Full simulation (default parameters)

```bash
python scripts/run.py --no-show --output results/figure.png
```

Or using the installed console script:

```bash
thermo-elastic-gaas --no-show --output results/figure.png
```

**What to expect on the console:**

```
Info
t_max =  3e-10
n_iter = 1200000
Elastic wave can reach to..  1417.95 (nm)
Saved figure to results/figure.png
```

The first run may take longer (~1–2 minutes) while Numba compiles the hot loops. Subsequent runs are faster.

### Quick smoke test (short simulation)

Useful to verify your environment without waiting for the full 1.2M time steps:

```bash
python scripts/run.py --t-max 1e-12 --no-show --output results/quick_test.png
pytest
```

### Run as a Python library

```python
from thermo_elastic import SimulationConfig, run_simulation
from thermo_elastic.plotting import plot_results

config = SimulationConfig()          # default parameters
result = run_simulation(config)

plot_results(result, save_path="results/figure.png", show=False)

print(result.n_iter)                 # 1200000
print(result.elastic_wave_reach_nm)  # 1417.95
```

### Validate against the original notebook

If you also have access to the source notebook, you can confirm the package matches it exactly:

```bash
python scripts/compare_notebook.py
```

This executes every cell in the notebook, runs the package, and reports the maximum absolute difference between all output arrays. With default parameters the result should be **Validation PASSED** with differences of 0.

---

## Expected output

### Reference figure

With default parameters, your output figure should match the reference below. A copy is stored in the repository at [`docs/images/expected_output.png`](images/expected_output.png).

![Expected output with default parameters](images/expected_output.png)

### Three panels explained

**Left — Displacement vs. depth**

- Cr film (0–180 nm): uniform compression to about **−0.10 nm** from thermal expansion mismatch.
- GaAs substrate: mostly flat, with small oscillations from reflected elastic waves and a **sharp spike near ~1450 nm** where the acoustic wave front has traveled.

**Center — Strain vs. depth**

- Cr film: constant compressive strain (~0.0005) while the film is uniformly heated.
- Substrate: near zero except at wave features; a large oscillatory spike at ~1450 nm marks the wave front.

**Right — XRD rocking curve**

- Log₁₀ diffracted intensity vs. incident angle (scan range ~26.0°).
- Main peak near **26.03°** with side fringes (Kiessig fringes) from the depth-dependent strain in GaAs.

### Reference numbers to check

Compare your run against these values (full details in [`docs/reference_outputs.json`](reference_outputs.json)):

| Quantity | Expected value |
|----------|----------------|
| Time steps (`n_iter`) | 1,200,000 |
| Elastic wave reach | 1417.95 nm |
| Max \|displacement\| | 0.0973 nm |
| Max \|strain\| | 0.00325 |
| XRD peak angle | 26.0335° |
| XRD peak log₁₀ intensity | 1.939 |
| Max Cr electron/phonon temperature | ~339 K |

If your numbers match these within floating-point tolerance, the simulation ran correctly.

---

## Changing parameters

Simulation parameters live in `SimulationConfig` (`src/thermo_elastic/config.py`). Example:

```python
from thermo_elastic import SimulationConfig, run_simulation

config = SimulationConfig(
    t_max=300e-12,      # simulation end time (s)
    L_film=180e-9,      # Cr film thickness (m)
    L_sub=1800e-9,      # GaAs substrate thickness (m)
    J=50.0,             # laser fluence (J/m²)
    G=42e16,            # electron–phonon coupling (W/m³/K)
)

result = run_simulation(config)
```

The CLI currently exposes `--t-max`; other parameters can be changed via the Python API or by editing `SimulationConfig` defaults.

---

## Project structure

```
src/thermo_elastic/
  thermal.py     Two-temperature model + elastic wave solver
  xrd.py         Dynamical diffraction + detector convolution
  pipeline.py    End-to-end orchestration
  config.py      SimulationConfig and DetectorConfig dataclasses
  plotting.py    Three-panel result figure
  cli.py         Console entry point
scripts/
  run.py         Command-line runner
  compare_notebook.py   Notebook validation script
tests/
  test_smoke.py  Fast pipeline smoke test
docs/
  GUIDE.md       This file
  images/        Reference output figures
```

---

## Troubleshooting

| Problem | Likely cause | Fix |
|---------|--------------|-----|
| `ImportError: scipy required for linear algebra` | Missing scipy | `pip install -e ".[dev]"` |
| First run very slow | Numba JIT compilation | Normal; wait for completion |
| Plot window doesn't appear | Running headless / remote | Use `--no-show` and open the saved PNG |
| `compare_notebook.py` can't find notebook | Notebook not on your machine | Only needed for cross-validation; run `scripts/run.py` instead |

---

## Documentation

- This guide: setup and default run
- [Paper validation](PAPER_VALIDATION.md): Sci. Rep. 2022 / Figure 3 reproduction
- [Reference metrics](reference_outputs.json): default-run numeric checks

