# Paper Validation — Sci. Rep. Fig. 3 (GaAs)

This document records how we connect this repository to the published paper and
how to reproduce / validate **Figure 3** (Cr/GaAs strain profile and rocking
curve at Δt = 1.8 ns).

## Paper

Jo, W., Kee, J., Kim, K., Landahl, E. C., Longbons, G., Walko, D. A., Wen, H.,
Lee, D. R. & Lee, S.
**Structural measurement of electron-phonon coupling and electronic thermal
transport across a metal-semiconductor interface.**
*Scientific Reports* **12**, 16606 (2022).

- DOI: https://doi.org/10.1038/s41598-022-20715-5
- Open access: https://www.nature.com/articles/s41598-022-20715-5

We are **not** attempting to reproduce Figure 2 (Si substrate). The XRD calculator
in this repo is GaAs-only; Fig. 2 is a different material.

## What “validation” means here

Goal: show that this codebase, with paper-matched parameters, produces the
**same class of result** as Sci. Rep. Fig. 3:

1. Near-interface thermal strain in GaAs at ~1.8 ns
2. An asymmetric GaAs (004) rocking curve with enhanced intensity on the
   **lower-angle** side of the Bragg peak

This is a physics / curve-shape validation, not a pixel-perfect copy of the
Nature figure styling.

The default notebook parameters (180 nm film, 300 ps, G = 42×10¹⁶) are a related
demo case and are **not** Fig. 3.

## Parameter mapping (preset `paper_fig3_gaas`)

| Paper quantity | Paper value | Code parameter | Mapped value |
|----------------|-------------|----------------|--------------|
| Cr thickness | 80 nm | `L_film` | 80e-9 m |
| Fluence | 8 mJ/cm² | `J` | 80 J/m² |
| Reflectivity | 0.6 | hardcoded `R_Cr` | 0.6 |
| Pulse | 50 fs, 800 nm | hardcoded | same |
| G (this work) | 84×10¹⁶ W m⁻³ K⁻¹ | `G` | 84e16 |
| k_e,eff | 18.7 W m⁻¹ K⁻¹ | `k_e_factor` | 93.7 / 18.7 ≈ 5.01 |
| k_s (GaAs, Table 1) | 5.1 W m⁻¹ K⁻¹ | `k_s_factor` | 5.1 / 55 ≈ 0.093 |
| σ_TBC (GaAs, Table 1) | 0.5×10⁸ W m⁻² K⁻¹ | `R_ps` | 1/σ_TBC = 2×10⁻⁸ |
| v_Cr | 6608 m/s | `cr_v_factor` | 6608 / 6477 |
| Time delay | 1.8 ns | `t_max` | 1.8e-9 |
| FD spatial step | 2.67 nm | `dz` | 2.67e-9 |
| Substrate depth | (X-ray depth scale) | `L_sub` | 10 μm (so acoustic wave does not hit absorbing BC before 1.8 ns) |

Source for Table 1 GaAs values:
https://www.nature.com/articles/s41598-022-20715-5/tables/1

## How to run

From the repo root (with the venv activated):

```bash
python scripts/run_paper_fig3.py --no-show
```

Or equivalently:

```bash
python scripts/run.py --preset paper_fig3_gaas --no-show \
  --output results/paper_fig3_gaas.png
```

Outputs (gitignored under `results/`; reference copies kept under `docs/`):

| File | Contents |
|------|----------|
| `results/paper_fig3_gaas.png` | Full-depth three-panel figure |
| `results/paper_fig3_gaas_zoom.png` | Near-interface strain + rocking curve (better Fig. 3 comparison) |
| `results/paper_fig3_gaas.npz` | Arrays for later quantitative comparison |
| `results/paper_fig3_gaas_summary.json` | Key metrics from the run |
| `docs/images/paper_fig3_gaas_zoom.png` | Checked-in reference zoom figure |
| `docs/paper_fig3_gaas_summary.json` | Checked-in metrics from the first validation run |

### Reference zoom figure (first validation run)

![Fig. 3 style zoom: near-interface strain and rocking curve](images/paper_fig3_gaas_zoom.png)

## What to compare visually against Fig. 3

Open the published Fig. 3 and `docs/images/paper_fig3_gaas_zoom.png` (or `results/paper_fig3_gaas_zoom.png`) side by side:

1. **Strain panel** — inhomogeneous strain concentrated near the Cr/GaAs
   interface (thermal gradient), not only a distant acoustic spike.
2. **XRD panel** — Bragg peak asymmetry toward **lower** incident angle
   (thermal expansion → larger lattice constant → Bragg condition shifts down).

Note: the full-depth three-panel plot still shows the acoustic wavefront near
~8.5 μm at 1.8 ns. That is physically expected; Fig. 3 in the paper zooms on
the near-interface thermal strain, so prefer the zoom figure for comparison.

## Figures on published Fig. 3 axes

`scripts/plot_fig3_comparison.py` replots the saved `results/paper_fig3_gaas.npz`
(no re-simulation) onto axes that match the published figure:

- **Strain, split z-axis** — two panels, z = 0–800 nm and z = 7900–8700 nm,
  matching the two halves of the paper's broken z-axis.
- **Diffracted intensity** — log scale (arb. units) vs `(θ − θ_Bragg)` in
  arcsec over −200 to +200 arcsec. `θ_Bragg` is taken as the dominant substrate
  Bragg peak of the computed curve (≈ 26.034°, consistent with the analytic
  GaAs (004) 10 keV Bragg angle).

```bash
python scripts/plot_fig3_comparison.py
```

Reference copies checked in:

- `docs/images/fig3_strain_split.png`
- `docs/images/fig3_intensity_arcsec.png`

![Strain vs z, split axis](images/fig3_strain_split.png)

![Diffracted intensity vs theta - theta_Bragg](images/fig3_intensity_arcsec.png)

Near-interface panel (0–800 nm) shows the thermal strain decaying over the first
~300 nm of the substrate; the far panel (7900–8700 nm) shows the bipolar
acoustic wavefront at 1.8 ns. The rocking curve shows the main Bragg peak at
0 arcsec with the lower-angle (negative arcsec) intensity enhancement.

## Known limitations / next tuning knobs

If the first run is qualitatively right but not quantitative:

- `R_ps` / σ_TBC mapping assumes flux = ΔT / R_ps (same units as paper TBC).
- Detector convolution is from the notebook instrument model, not a perfect
  match to APS 7ID-C resolution.
- `cr_density_factor = 0.85` follows the notebook polycrystalline adjustment;
  the paper discusses grain-boundary effects mainly through k_e.
- XRD angle window may need widening if the shoulder sits outside the scan.

Record any retuned values and resulting metrics in
`docs/paper_fig3_gaas_summary.json` / a dated subsection below.

## Run log

| Date | Preset | Result | Notes |
|------|--------|--------|-------|
| 2026-07-18 | `paper_fig3_gaas` | Qualitatively consistent with Fig. 3 | Near-interface mean strain ~4.2e-5 (max ~9.0e-4). XRD lower-angle asymmetry = +0.40 (left − right mean log10 I). Acoustic front at 8508 nm as expected. See `docs/paper_fig3_gaas_summary.json`. |

## Related repositories

- Combined paper-reproduction package: this repo (`thermo-elastic-gaas`)
- Split strain step: https://github.com/elandahl/strain-wave-simulation
- Split XRD step: https://github.com/elandahl/xrd-strain-simulation

Do **not** modify local slide decks / Keynote files (e.g. `docs/TRXS_experiments.key`)
as part of this validation workflow; keep paper provenance in markdown / CITATION
files only.
