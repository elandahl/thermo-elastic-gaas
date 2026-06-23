#!/usr/bin/env python3
"""Execute the original notebook and compare outputs to the package."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import nbformat
import numpy as np

from thermo_elastic import SimulationConfig, run_simulation

NOTEBOOK_PATH = Path.home() / "Projects" / "thermo_elastic_GaAs.ipynb"
RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"


def run_notebook() -> dict:
    """Execute all code cells from the source notebook."""
    nb = nbformat.read(NOTEBOOK_PATH, as_version=4)
    namespace: dict = {}

    for cell in nb.cells:
        if cell.cell_type == "code" and cell.source.strip():
            exec(cell.source, namespace)

    return namespace


def save_notebook_figure(ns: dict, path: Path) -> None:
    z_strain = ns["z_strain"]
    u_save = ns["u_save"]
    strain = ns["strain"]
    th_xrd = ns["th_xrd_GaAs"]
    intensity = ns["I_GaAs"]

    fig, axes = plt.subplots(1, 3, figsize=(15, 4))

    axes[0].plot(z_strain * 1e9, u_save * 1e9, "-k")
    axes[0].set_xlabel("distance (nm)", size=15)
    axes[0].set_ylabel("displacement (nm)", size=15)
    axes[0].tick_params(labelsize=15)

    axes[1].plot(z_strain * 1e9, strain, "-k")
    axes[1].set_xlabel("distance (nm)", size=15)
    axes[1].set_ylabel("strain", size=15)
    axes[1].tick_params(labelsize=15)

    axes[2].plot(th_xrd, intensity, "-k")
    axes[2].tick_params(labelsize=15)
    axes[2].set_xlabel("Incident angle(deg)", size=15)
    axes[2].set_ylabel("Intensity", size=15)

    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def max_abs_diff(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.max(np.abs(a - b)))


def main() -> int:
    if not NOTEBOOK_PATH.exists():
        print(f"Notebook not found: {NOTEBOOK_PATH}", file=sys.stderr)
        return 1

    print("Running original notebook...")
    ns = run_notebook()

    notebook_npz = RESULTS_DIR / "notebook_outputs.npz"
    np.savez(
        notebook_npz,
        z=ns["z_strain"],
        displacement=ns["u_save"],
        strain=ns["strain"],
        xrd_angle_deg=ns["th_xrd_GaAs"],
        xrd_intensity=ns["I_GaAs"],
        T_e=ns["Te"],
        T_p=ns["Tp"],
        T_s=ns["Ts"],
    )
    print(f"Saved notebook arrays to {notebook_npz}")

    notebook_figure = RESULTS_DIR / "notebook_validation.png"
    save_notebook_figure(ns, notebook_figure)
    print(f"Saved notebook figure to {notebook_figure}")

    print("\nRunning package...")
    package_result = run_simulation(SimulationConfig(), verbose=True)

    package_npz = RESULTS_DIR / "package_outputs.npz"
    np.savez(
        package_npz,
        z=package_result.z,
        displacement=package_result.displacement,
        strain=package_result.strain,
        xrd_angle_deg=package_result.xrd_angle_deg,
        xrd_intensity=package_result.xrd_intensity,
        T_e=package_result.T_e,
        T_p=package_result.T_p,
        T_s=package_result.T_s,
    )
    print(f"Saved package arrays to {package_npz}")

    comparisons = {
        "displacement": max_abs_diff(ns["u_save"], package_result.displacement),
        "strain": max_abs_diff(ns["strain"], package_result.strain),
        "xrd_intensity": max_abs_diff(ns["I_GaAs"], package_result.xrd_intensity),
        "T_e": max_abs_diff(ns["Te"], package_result.T_e),
        "T_p": max_abs_diff(ns["Tp"], package_result.T_p),
        "T_s": max_abs_diff(ns["Ts"], package_result.T_s),
    }

    report = {
        "notebook_path": str(NOTEBOOK_PATH),
        "package_figure": str(RESULTS_DIR / "validation_full.png"),
        "notebook_figure": str(notebook_figure),
        "max_abs_diff": comparisons,
        "notebook_summary": {
            "max_displacement_nm": float(np.max(np.abs(ns["u_save"])) * 1e9),
            "max_strain": float(np.max(np.abs(ns["strain"]))),
            "xrd_peak_angle_deg": float(
                ns["th_xrd_GaAs"][np.argmax(ns["I_GaAs"])]
            ),
            "xrd_peak_log10_intensity": float(np.max(ns["I_GaAs"])),
        },
        "package_summary": {
            "max_displacement_nm": float(
                np.max(np.abs(package_result.displacement)) * 1e9
            ),
            "max_strain": float(np.max(np.abs(package_result.strain))),
            "xrd_peak_angle_deg": float(
                package_result.xrd_angle_deg[np.argmax(package_result.xrd_intensity)]
            ),
            "xrd_peak_log10_intensity": float(np.max(package_result.xrd_intensity)),
            "n_iter": package_result.n_iter,
            "elastic_wave_reach_nm": package_result.elastic_wave_reach_nm,
        },
    }

    report_path = RESULTS_DIR / "comparison_report.json"
    report_path.write_text(json.dumps(report, indent=2))
    print(f"\nSaved comparison report to {report_path}")

    print("\n=== Comparison (max absolute difference) ===")
    for name, value in comparisons.items():
        print(f"  {name}: {value:.3e}")

    tolerance = 1e-10
    passed = all(value <= tolerance for value in comparisons.values())
    print(f"\nValidation {'PASSED' if passed else 'FAILED'} (tolerance={tolerance:.0e})")
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
