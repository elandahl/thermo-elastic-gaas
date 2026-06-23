"""Plotting utilities."""

from pathlib import Path

import matplotlib.pyplot as plt

from thermo_elastic.models import SimulationResult


def plot_results(
    result: SimulationResult,
    save_path: str | Path | None = None,
    show: bool = True,
) -> plt.Figure:
    """Create the three-panel displacement / strain / XRD figure."""
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))

    axes[0].plot(result.z * 1e9, result.displacement * 1e9, "-k")
    axes[0].set_xlabel("distance (nm)", size=15)
    axes[0].set_ylabel("displacement (nm)", size=15)
    axes[0].tick_params(labelsize=15)

    axes[1].plot(result.z * 1e9, result.strain, "-k")
    axes[1].set_xlabel("distance (nm)", size=15)
    axes[1].set_ylabel("strain", size=15)
    axes[1].tick_params(labelsize=15)

    axes[2].plot(result.xrd_angle_deg, result.xrd_intensity, "-k")
    axes[2].tick_params(labelsize=15)
    axes[2].set_xlabel("Incident angle(deg)", size=15)
    axes[2].set_ylabel("Intensity", size=15)

    fig.tight_layout()

    if save_path is not None:
        save_path = Path(save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, dpi=150, bbox_inches="tight")

    if show:
        plt.show()

    return fig
