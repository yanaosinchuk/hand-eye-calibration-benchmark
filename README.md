# Comparing OpenCV Hand-Eye Calibration Methods for AX = XB Using Both Synthetic and Experimental Data

Bachelor's thesis project in Applied Mathematics at Hochschule Darmstadt.

This project compares the five OpenCV hand-eye calibration methods: **Tsai-Lenz, Park-Martin, Horaud-Dornaika, Andreff-Horaud-Espiau and Daniilidis**. It combines controlled synthetic experiments, simulation along recorded DENSO robot motions, and prediction of held-out laboratory images.

- [Thesis PDF](paper/main.pdf) and [LaTeX source](paper/main.tex)
- [Current laboratory results](results/laboratory_2026-11-30/)
- [Detailed experiment record](EXPERIMENT.md)
- [Verification and provenance](docs/reproducibility-check.md)

## What each script does

| Script | Purpose |
| --- | --- |
| [benchmark.py](benchmark.py) | Generates synthetic observations and compares methods across pose counts, orientation profiles and noise levels. No laboratory files are needed. |
| [laboratory.py](laboratory.py) | Reads checkerboard images and robot poses, performs held-out validation, and runs a noisy simulation along the recorded July trajectory. |
| [circle_diagnostic.py](circle_diagnostic.py) | Checks whether circular-target images and robot records have compatible relative rotation angles. It does not compare the five calibration methods. |
| [scripts/build_paper_results.py](scripts/build_paper_results.py) | Audits saved numerical results and rebuilds thesis tables and figures. It does not rerun calibration. |

The camera is stationary and the target moves with the robot's tool. The estimated transformation maps camera coordinates into robot-base coordinates.

## Install

Use **Python 3.12** for the reference setup. From the repository root, install the numerical dependencies:

```bash
python -m pip install -r requirements.txt
```

This installs NumPy 2.2.6 and headless OpenCV 4.12.0.88. Other numerical-script imports are part of Python's standard library.

To regenerate paper tables and figures, also install:

```bash
python -m pip install -r requirements-paper.txt
```

This adds Matplotlib 3.10.8. A LaTeX installation is separate from the Python requirements.

## Laboratory folders

Keep these folders at the repository root, beside the Python scripts. The scripts use the existing names and expected image filenames.

| Folder | Role in the current code |
| --- | --- |
| [24_06_21_HandAugeOpenCV](24_06_21_HandAugeOpenCV/) | Used by `laboratory.py`: `RobotPoses.ods` and `img01.png`, `img02.png`, etc. |
| [24_06_21_HandAugeOpenCV_VS050](24_06_21_HandAugeOpenCV_VS050/) | Additional June acquisition/project records; not read by the current Python pipeline. |
| [24_07_03_HandAugeHalcon](24_07_03_HandAugeHalcon/) | Used by both laboratory scripts: `denso_pos_data.txt`, checkerboard images in `run1_opencv/`, and circle images in `run2_halcon/`. |
| [24_07_09_HandAugeOpenCV_neuesSetup](24_07_09_HandAugeOpenCV_neuesSetup/) | Additional setup records; not read by the current Python pipeline. |

Inside the July folder, `WinCaps_HandAuge_24_03_07/` is reserved for the original DENSO robot project. Its contents are **not required as calibration inputs** by any current Python script. Robot poses are read from the exported text table.

## Run

Run these commands from the repository root.

### Controlled synthetic experiments

```bash
python benchmark.py --model poses --output outputs/poses
python benchmark.py --model pixels --output outputs/pixels
```

Defaults are 100 trials and seed 42. `poses` perturbs poses directly; `pixels` perturbs robot poses and image points, then recovers target poses with PnP. Both vary pose count and orientation diversity.

### Laboratory processing and trajectory simulation

With the extracted data folders beside the scripts:

```bash
python laboratory.py
python circle_diagnostic.py
```

In PyCharm, select the script and run it with **Script parameters left empty**. Each script defaults to its own directory as the data root.

If the extracted datasets are elsewhere, pass their parent directory:

```bash
python laboratory.py "path/to/extracted-data"
python circle_diagnostic.py "path/to/extracted-data"
```

That directory must contain the named dataset folders, rather than only the files from inside one dataset. An original ZIP is also supported:

```bash
python laboratory.py Data4Osinchuk.zip
python circle_diagnostic.py Data4Osinchuk.zip
```

The ZIP must contain the expected dataset paths directly. For fewer Monte Carlo repetitions, add `--trials 5` to the laboratory command; real-image validation still runs.

## Outputs and interpretation

By default, `laboratory.py` writes to `outputs/laboratory/` beside the script. It prints progress; the simulation CSV and final summary are saved after the simulation loop completes.

| Output | Meaning |
| --- | --- |
| `geometry.npz` | Robot poses, detected corners, fitted camera parameters and nominal simulation transformations. |
| `held_out.csv` | July leave-one-pose-out predictions. |
| `june_held_out.csv` | June leave-one-pose-out predictions. |
| `june_corrections.csv` | Log of inferred corrections to the June robot table. |
| `simulation.csv` | Individual trajectory-simulation errors and solver statuses. |
| `summary.csv` | Median, P95 and rejection count per method, pose count and noise level. |

Each generic benchmark writes `trials.csv` and `summary.csv` to its selected output folder. The circle diagnostic prints to the console and does not save a CSV.

The laboratory replay uses 8, 12, 16 and 20 poses, three noise levels, 100 trials and five methods: **6,000 method attempts**. Its low/high noise standard deviations per component are respectively 0.1/0.5 degrees for robot rotation, 0.5/2 mm for robot position, and 0.25/1 px for image coordinates. All methods receive the same observations within a trial.

Errors in degrees and millimetres compare simulated estimates with the known synthetic reference. Real-image pose errors compare against image-based PnP; pixel RMSE measures prediction of detected corners. These real-data scores describe **prediction consistency**, not independently measured absolute camera-pose accuracy. P95 is a percentile, not a worst-case bound. Status `ok` means an accepted transformation, not necessarily an accurate one.

## Recorded findings

The current thesis tables use the [30 November laboratory run](results/laboratory_2026-11-30/), preserved separately from the older [reference laboratory record](results/thesis/). Exact local runtime versions were not embedded in the supplied run; see its [provenance](results/laboratory_2026-11-30/provenance.json).

For 20 poses, translation errors in mm are:

| Method | Low-noise mean | High-noise mean | High-noise median |
| --- | ---: | ---: | ---: |
| Tsai | 1.17 | 7.57 | 7.25 |
| Park | 1.16 | 5.57 | 5.25 |
| Horaud | 1.17 | 5.57 | 5.26 |
| Andreff | 1.92 | 9.02 | 8.61 |
| Daniilidis | 1.06 | 3436.64 | 4.72 |

Daniilidis has the lowest low-noise mean position error for every tested replay pose count and the lowest median held-out image error in both laboratory series. Under high noise, rare extreme estimates change the recommendation: at 20 poses its maximum error is about 182 m, despite all replay attempts returning accepted outputs. Park/Horaud are the stronger starting point for high-noise mean position error on this trajectory. No method is universally best.

Full means, medians, P95 values and maxima are in [summary_statistics.csv](results/laboratory_2026-11-30/summary_statistics.csv). Finite outliers are retained rather than clipped.

## Compare calculation units: mm, cm and m

Run the separate experiment directly in PyCharm or from the repository root:

```bash
python unit_sensitivity.py
# Smaller comparison, restricted to the hand-eye solver:
python unit_sensitivity.py --poses 20 --stage solver --trials 100
```

It uses the committed `results/laboratory_2026-11-30/geometry.npz` and needs no photographs or additional dependencies. The default runs 100 paired trials, 8/12/16/20 poses, three noise levels, three units and all five methods in two stages (36,000 method attempts):

- `solver`: PnP runs once in mm; robot and target translations are then rescaled together before hand-eye calibration.
- `pipeline`: the same image observations are passed through PnP with target geometry in each selected unit, followed by hand-eye calibration. Intrinsics and distortion stay fixed.

Noise is generated once in physical mm/degrees/pixels and reused across units. Translations are consistently converted, and all final position errors are reported in **mm**. This compares computational units, not physical measurement precision. The saved geometry supplies a synthetic reference, not independent laboratory ground truth. Float64 geometry/features are used in this new comparison, so it is not an exact reproduction of the older supplied run.

A complete 100-trial [reference comparison](results/unit_sensitivity/) is retained separately, including the compressed raw attempts. These new results do not replace the thesis's existing mm-based records.

Read `outputs/unit_sensitivity/report.md` for the mean-error comparison. `summary.csv` also reports rotation errors, medians, P95, maxima, failures, large-error counts and paired changes relative to mm; `trials.csv` preserves every attempt. `metadata.json` records versions, settings and file hashes. The report identifies the lowest mean position error among units with the fewest failures, treating small numerical differences as ties; this does not establish a universal best unit. Coupled solvers may change their effective rotation/translation weighting when lengths are rescaled.

## Data handling and circle diagnostic

- The June parser divides eight unusually large table entries by 1,000, assuming missing decimal separators. These inferred changes are logged and require confirmation against controller records.
- July checkerboard images P47/P48 were identified as byte-identical with different pose labels. Both are excluded from real-image fitting/scoring; their logged robot poses remain in synthetic replay.
- The laboratory checkerboard model assumes 11 by 8 inner corners at 12 mm spacing. Target geometry and the robot angle convention `Rz @ Ry @ Rx` must match the physical data.
- The real-validation loop currently stops on a solver exception rather than recording a failed fold.

The circle diagnostic compares pose-ID pairing with row-order pairing using relative rotation-angle differences. Smaller differences support consistency but do not prove correspondence or a complete metric calibration. It preserves original image positions when detections fail and **skips row-order comparison when image-file and robot-row counts differ**. It lists files recursively, but opens only circle images matching `run2_halcon/hal_p<number>.png`.

Circular-target numbers in the existing thesis and experiment record describe an **archived diagnostic implementation**. Its old row-order baseline should not be presented as output of the updated script. Rerun the current script for current console results.

## Rebuild tables, figures and thesis

```bash
python -m pip install -r requirements.txt -r requirements-paper.txt
python scripts/build_paper_results.py
```

The builder reads committed records in `results/poses/`, `results/pixels/` and `results/laboratory_2026-11-30/`. It checks all 6,000 raw replay rows against the 60 supplied summaries, derives mean/max statistics, and aggregates the 165 held-out predictions. It does **not** automatically substitute fresh files from `outputs/` or rerun calibration.

To compile the self-contained paper with pdfLaTeX, BibTeX and the packages listed in `paper/main.tex`:

```bash
cd paper
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Alternatively run `pdflatex main.tex`, `bibtex main`, then `pdflatex main.tex` twice. For Overleaf, upload the contents of `paper/`, preserving `generated/` and `figures/`, and select pdfLaTeX. The original acquisition archive is not needed to build the paper from committed tables and figures.

See the [verification record](docs/reproducibility-check.md) for the earlier reference rerun and the separate audit of the supplied local run.

## Author

Yana Osinchuk - B.Sc. Applied Mathematics, Hochschule Darmstadt.
