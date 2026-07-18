"""CLI module registered as console script."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from thermo_elastic.config import SimulationConfig
from thermo_elastic.pipeline import run_simulation
from thermo_elastic.plotting import plot_results
from thermo_elastic.presets import get_preset, list_presets


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run Cr/GaAs thermoelastic simulation and XRD calculation."
    )
    parser.add_argument(
        "--preset",
        choices=list_presets(),
        default="default",
        help="Named parameter set (see docs/PAPER_VALIDATION.md)",
    )
    parser.add_argument(
        "--t-max",
        type=float,
        default=None,
        help="Override simulation end time in seconds",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("results/figure.png"),
        help="Path to save the output figure",
    )
    parser.add_argument(
        "--save-arrays",
        type=Path,
        default=None,
        help="Optional path to save result arrays as .npz",
    )
    parser.add_argument(
        "--summary",
        type=Path,
        default=None,
        help="Optional path to write a JSON summary of key metrics",
    )
    parser.add_argument(
        "--no-show",
        action="store_true",
        help="Do not display the plot interactively",
    )
    args = parser.parse_args()

    config: SimulationConfig = get_preset(args.preset)
    if args.t_max is not None:
        config.t_max = args.t_max

    print(f"Using preset: {args.preset}")
    print(
        f"  L_film={config.L_film*1e9:.1f} nm, L_sub={config.L_sub*1e9:.1f} nm, "
        f"dz={config.dz*1e9:.3f} nm, t_max={config.t_max*1e12:.1f} ps"
    )
    print(
        f"  G={config.G:.3e}, J={config.J}, R_ps={config.R_ps:.3e}, "
        f"k_e_factor={config.k_e_factor:.3f}, k_s_factor={config.k_s_factor:.4f}"
    )

    result = run_simulation(config=config)
    plot_results(result, save_path=args.output, show=not args.no_show)
    print(f"Saved figure to {args.output}")

    if args.save_arrays is not None:
        args.save_arrays.parent.mkdir(parents=True, exist_ok=True)
        np.savez(
            args.save_arrays,
            z=result.z,
            displacement=result.displacement,
            strain=result.strain,
            T_e=result.T_e,
            T_p=result.T_p,
            T_s=result.T_s,
            xrd_angle_deg=result.xrd_angle_deg,
            xrd_intensity=result.xrd_intensity,
            n_iter=result.n_iter,
            elastic_wave_reach_nm=result.elastic_wave_reach_nm,
        )
        print(f"Saved arrays to {args.save_arrays}")

    if args.summary is not None:
        peak_idx = int(np.argmax(result.xrd_intensity))
        summary = {
            "preset": args.preset,
            "t_max_s": config.t_max,
            "L_film_m": config.L_film,
            "L_sub_m": config.L_sub,
            "dz_m": config.dz,
            "G": config.G,
            "J": config.J,
            "R_ps": config.R_ps,
            "k_e_factor": config.k_e_factor,
            "k_s_factor": config.k_s_factor,
            "n_iter": result.n_iter,
            "elastic_wave_reach_nm": result.elastic_wave_reach_nm,
            "max_displacement_nm": float(np.max(np.abs(result.displacement)) * 1e9),
            "max_strain": float(np.max(np.abs(result.strain))),
            "xrd_peak_angle_deg": float(result.xrd_angle_deg[peak_idx]),
            "xrd_peak_log10_intensity": float(result.xrd_intensity[peak_idx]),
            "figure": str(args.output),
        }
        args.summary.parent.mkdir(parents=True, exist_ok=True)
        args.summary.write_text(json.dumps(summary, indent=2))
        print(f"Saved summary to {args.summary}")


if __name__ == "__main__":
    main()
