#!/usr/bin/env python3
"""CLI entry point for thermo-elastic GaAs simulation."""

import argparse
from pathlib import Path

from thermo_elastic.config import SimulationConfig
from thermo_elastic.pipeline import run_simulation
from thermo_elastic.plotting import plot_results


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run Cr/GaAs thermoelastic simulation and XRD calculation."
    )
    parser.add_argument(
        "--t-max",
        type=float,
        default=300e-12,
        help="Simulation end time in seconds (default: 300e-12)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("results/figure.png"),
        help="Path to save the output figure",
    )
    parser.add_argument(
        "--no-show",
        action="store_true",
        help="Do not display the plot interactively",
    )
    args = parser.parse_args()

    config = SimulationConfig(t_max=args.t_max)
    result = run_simulation(config=config)

    plot_results(result, save_path=args.output, show=not args.no_show)
    print(f"Saved figure to {args.output}")


if __name__ == "__main__":
    main()
