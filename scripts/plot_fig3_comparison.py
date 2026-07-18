#!/usr/bin/env python3
"""Replot saved Fig. 3 run data on axes matching Sci. Rep. Fig. 3.

No simulation is run here; this only reads results/paper_fig3_gaas.npz and
produces figures whose axes match the published figure for by-eye comparison:

- Strain vs z split into two depth windows (0-800 nm and 7900-8700 nm),
  matching the two halves of the published split z-axis.
- Diffracted intensity on a log scale (arbitrary units) vs
  (theta - theta_Bragg) in arcseconds, over -200 to +200 arcsec.

See docs/PAPER_VALIDATION.md.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

DEG_TO_ARCSEC = 3600.0

# Depth windows (nm) matching the published split strain axis.
NEAR_WINDOW_NM = (0.0, 800.0)
FAR_WINDOW_NM = (7900.0, 8700.0)

# Diffraction x-axis window (arcsec).
ARCSEC_WINDOW = (-200.0, 200.0)


def plot_strain_split(z_nm: np.ndarray, strain: np.ndarray, out_path: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))

    for ax, (lo, hi) in zip(axes, (NEAR_WINDOW_NM, FAR_WINDOW_NM)):
        mask = (z_nm >= lo) & (z_nm <= hi)
        ax.plot(z_nm[mask], strain[mask], "-k")
        ax.set_xlim(lo, hi)
        ax.set_xlabel("z (nm)")
        ax.axhline(0.0, color="0.7", lw=0.8)

    axes[0].set_ylabel("strain")
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def plot_intensity_arcsec(
    angle_deg: np.ndarray,
    log10_intensity: np.ndarray,
    out_path: Path,
) -> float:
    # The dominant sharp peak is the equilibrium substrate Bragg peak.
    theta_bragg = float(angle_deg[int(np.argmax(log10_intensity))])
    delta_arcsec = (angle_deg - theta_bragg) * DEG_TO_ARCSEC

    mask = (delta_arcsec >= ARCSEC_WINDOW[0]) & (delta_arcsec <= ARCSEC_WINDOW[1])

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(delta_arcsec[mask], log10_intensity[mask], "-k")
    ax.set_xlim(*ARCSEC_WINDOW)
    ax.set_xlabel(r"$\theta - \theta_{Bragg}$ (arcsec)")
    ax.set_ylabel("log intensity (arb. units)")
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return theta_bragg


def main() -> None:
    repo = Path(__file__).resolve().parents[1]
    npz_path = repo / "results" / "paper_fig3_gaas.npz"
    if not npz_path.exists():
        raise SystemExit(
            f"Missing {npz_path}. Run scripts/run_paper_fig3.py first."
        )

    data = np.load(npz_path)
    z_nm = data["z"] * 1e9
    strain = data["strain"]
    angle_deg = data["xrd_angle_deg"]
    # Stored intensity is already log10 (see pipeline).
    log10_intensity = data["xrd_intensity"]

    results = repo / "results"
    docs_images = repo / "docs" / "images"

    strain_path = results / "fig3_strain_split.png"
    intensity_path = results / "fig3_intensity_arcsec.png"

    plot_strain_split(z_nm, strain, strain_path)
    theta_bragg = plot_intensity_arcsec(angle_deg, log10_intensity, intensity_path)

    # Keep checked-in reference copies for collaborators.
    plot_strain_split(z_nm, strain, docs_images / "fig3_strain_split.png")
    plot_intensity_arcsec(angle_deg, log10_intensity, docs_images / "fig3_intensity_arcsec.png")

    print(f"theta_Bragg (peak) = {theta_bragg:.5f} deg")
    print(f"Saved {strain_path}")
    print(f"Saved {intensity_path}")
    print("Saved reference copies under docs/images/")


if __name__ == "__main__":
    main()
