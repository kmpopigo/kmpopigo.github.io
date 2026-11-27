# KM-PoPiGo: figure-level reproduction package

This package contains the minimum public code and data needed to reproduce the numerical panels of the six main figures and Supplementary Tables 1–27 for **COMMSMED-26-1932**.

## Scope and boundaries

This is a **figure-level reproduction package**, not a complete reimplementation of the original analyses. It starts from the numerical summaries and analysis outputs used for the published displays. It does not rerun patient-level reconstruction, literature extraction, image digitisation, optimisation, or the full experimental pipeline from raw records.

Included:

- Numerical data and plotting scripts for main Figs. 1–6, as detailed in `metadata/manifest.csv`.
- The 27 final, numbered Supplementary Tables as CSV files.
- Data validation, release checks, and one-command execution.

Not included:

- Raw or processed patient-level survival records, private clinical data, rater-identifying information, or the original annotation workspace.
- Supplementary Figure reproduction code or Supplementary Figure source data.
- Procedural diagrams without numerical axes. Main Fig. 1c, Fig. 3e, and Fig. 5a and c are therefore not programmatically redrawn.
- Original Kaplan–Meier coordinates for Fig. 6. Only the summary statistics printed in that figure are included and plotted.

The plotting scripts redraw the supported numerical panels. They do not claim pixel-identical reconstruction of the complete, typeset multi-panel figures. Third-party study data remain subject to their original terms; the package license does not relicense those underlying works or grant new rights to them.

## Requirements

Python 3.10 or later is recommended. Install the four dependencies with:

```bash
python -m pip install -r requirements.txt
```

No R installation, network access, external files, or project-specific environment variables are required.

## Run all checks and redraw the main numerical panels

From the package root:

```bash
python code/run_all.py
```

Generated PDF, PNG, and summary CSV files are written to `outputs/`. This directory is intentionally excluded from version control.

Run an individual figure script if needed:

```bash
python code/main_figures/figure_03.py
```

## Repository layout

```text
code/
  common.py
  check_release.py
  validate_data.py
  run_all.py
  main_figures/figure_01.py ... figure_06.py
data/
  main_figures/figure_01/ ... figure_06/
  supplementary_tables/Supplementary_Table_01.csv ... Supplementary_Table_27.csv
metadata/
  manifest.csv
  table_catalog.csv
```

## Data notes

Image and curve identifiers in the main-figure analysis files are anonymous display identifiers such as `IMG0001` and `CURVE0001`. The KM image identifiers in Supplementary Tables 10, 25, and 26 are already published figure identifiers, not patient identifiers.

The aggregate KM coordinates in Fig. 4a describe plotted curves, not individual patient records. Fig. 6 is explicitly labelled as summary-only. No patient-level `time` and event-status record pairs are distributed in this package.

Supplementary Tables 4–7 are data dictionaries. Table 18 uses `status` as an optimisation quality-control label, not a patient event indicator. These distinctions are enforced by the release checks.

## License

The original code in this package is released under the MIT License; see `LICENSE`. The data files are supplied for verification and reproduction of the associated manuscript. Rights in third-party data and published figures are not changed by this code license.
