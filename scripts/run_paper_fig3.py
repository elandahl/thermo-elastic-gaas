#!/usr/bin/env python3
"""Reproduce Sci. Rep. Fig. 3 (Cr/GaAs at Δt = 1.8 ns).

See docs/PAPER_VALIDATION.md for parameter mapping and validation criteria.
"""

from __future__ import annotations

import json
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np

from thermo_elastic.cli import main
from thermo_elastic.presets import paper_fig3_gaas


def write_zoom_figure(npz_path: Path, png_path: Path, film_nm: float = 80.0) -> None:
    data = np.load(npz_path)
    z_nm = data["z"] * 1e9
    strain = data["strain"]
    angle = data["xrd_angle_deg"]
    inten = data["xrd_intensity"]
    mask = z_nm <= film_nm + 2000

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    axes[0].plot(z_nm[mask], strain[mask], "-k")
    axes[0].axvline(film_nm, color="0.6", ls="--", lw=1, label="Cr/GaAs interface")
    axes[0].set_xlabel("distance (nm)", size=13)
    axes[0].set_ylabel("strain", size=13)
    axes[0].set_title("Near-interface strain (Fig. 3 style zoom)")
    axes[0].legend(fontsize=10)
    axes[0].tick_params(labelsize=12)

    axes[1].plot(angle, inten, "-k")
    axes[1].set_xlabel("Incident angle (deg)", size=13)
    axes[1].set_ylabel("log10 Intensity", size=13)
    axes[1].set_title("GaAs (004) rocking curve")
    axes[1].tick_params(labelsize=12)

    fig.tight_layout()
    png_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(png_path, dpi=150, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    results = Path("results")
    figure = results / "paper_fig3_gaas.png"
    arrays = results / "paper_fig3_gaas.npz"
    summary = results / "paper_fig3_gaas_summary.json"
    zoom = results / "paper_fig3_gaas_zoom.png"

    sys.argv = [
        "run_paper_fig3.py",
        "--preset",
        "paper_fig3_gaas",
        "--output",
        str(figure),
        "--save-arrays",
        str(arrays),
        "--summary",
        str(summary),
        *sys.argv[1:],
    ]
    main()
    write_zoom_figure(arrays, zoom, film_nm=paper_fig3_gaas().L_film * 1e9)
    print(f"Saved Fig. 3 zoom figure to {zoom}")

    # Enrich summary with asymmetry diagnostics for the validation log.
    data = np.load(arrays)
    z_nm = data["z"] * 1e9
    strain = data["strain"]
    angle = data["xrd_angle_deg"]
    inten = data["xrd_intensity"]
    film_end = paper_fig3_gaas().L_film * 1e9
    near = (z_nm >= film_end) & (z_nm <= film_end + 2000)
    peak = int(np.argmax(inten))
    left = (angle < angle[peak]) & (angle > angle[peak] - 0.03)
    right = (angle > angle[peak]) & (angle < angle[peak] + 0.03)
    payload = json.loads(summary.read_text())
    payload.update(
        {
            "near_interface_strain_max": float(strain[near].max()),
            "near_interface_strain_mean": float(strain[near].mean()),
            "xrd_lower_angle_mean_log10I": float(inten[left].mean()),
            "xrd_higher_angle_mean_log10I": float(inten[right].mean()),
            "xrd_asymmetry_left_minus_right": float(
                inten[left].mean() - inten[right].mean()
            ),
            "zoom_figure": str(zoom),
        }
    )
    summary.write_text(json.dumps(payload, indent=2))
    print(f"Updated summary diagnostics in {summary}")
