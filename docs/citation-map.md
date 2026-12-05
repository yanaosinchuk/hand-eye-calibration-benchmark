# Manuscript source and result provenance

The manuscript uses the requested title, Comparing OpenCV Hand-Eye Calibration Methods for AX = XB Using Both Synthetic and Experimental Data. It retains the original introduction, title-page presentation, Latin Modern typography, default article page layout, paragraph spacing and thesis structure. Every main chapter and appendix starts on a fresh page. The five OpenCV hand-eye methods form the shortened theoretical framework. General matrix algebra, basic coordinate tutorials, worked foundation examples and their former 104-equation inventory have been removed. Numeric citations are generated with natbib and BibTeX (`unsrtnat`). A subsection's shared source is normally cited once in its closing paragraph; distinct sources remain beside the relevant discussion.

## Introduction

The motivation, research question, scope and reading guide are retained as a separate introduction. `marr2010` supports the original attributed opening quotation; `wenhardtde`, `tsai` and `halconde` support the calibration setting. `eauncertainty` distinguishes physical repeatability and reference-based accuracy from the numerical sensitivity and held-out consistency that were actually evaluated. The personal preface preserves the original acknowledgment to Prof. Dr. Thomas Maerz and adds the author's gratitude to Prof. Dr. Neser for his creative ideas, laboratory access and support.

## Method and implementation claims

| Key | Used for |
| --- | --- |
| `tsai` | Tsai-Lenz quaternion-vector rotation system and separate translation fit |
| `park` | Park-Martin rotation-logarithm alignment |
| `horaud` | Horaud-Dornaika quaternion eigenproblem; the implemented separable method is distinguished from other procedures in the original article |
| `andreff` | Joint linear rotation/translation system with row-wise vectorisation |
| `daniilidis` | Dual-quaternion constraints and coupled calibration |
| `opencv` | Camera calibration, projection, PnP, hand-eye input/output conventions and feature-refinement interfaces |
| `opencvsource` | Actual OpenCV 4.12.0 solver behaviour, including Tsai thresholds/identity fallback, Park inverse square root, Andreff normalisation and Daniilidis SVD/quadratic construction |
| `halconde` | Fixed-camera/fixed-mount geometric chain and acquisition conventions |
| `eauncertainty` | Distinction between reference-based error, observation consistency and repeated acquisition; correlated observations |

The inspected OpenCV source is `modules/calib3d/src/calibration_handeye.cpp` at tag `4.12.0`, blob `cd4999a61831d7cf20831ed7ffd138194be49a73`. The former bibliography pointed to a 5.x source snapshot. The current citation matches the installed experiment version; the mathematical routines were compared with that earlier snapshot and the observed differences were source syntax rather than solver mathematics.

The principal method equations are adapted to the manuscript's conventions. The framework first expands the common equation `A_l X = X B_l` into its rotation and translation blocks, then traces each method back to those same blocks. It gives the shared translation least-squares fit for Tsai, Park and Horaud; quaternion recovery and multiplication matrices; the row-vectorisation derivation of Andreff's joint system; and the rotation/translation expansion and decoding of Daniilidis's dual-quaternion equation. Quaternion multiplication is written with a star, while the Kronecker product uses a tensor-product symbol. A closing comparison distinguishes a shared unknown from identical noisy-data objectives.

The common relations and all five method formulations are attributed to original papers and/or the inspected implementation. Tsai's thresholds apply to the scaled vectors `P = 2 q_v`, not to unscaled unit-quaternion vector parts. No new independent solver implementation is claimed. The numerical solver source and older reference measurements are preserved. The current revision adds a separate user-supplied run and extends the reporting to means and extreme errors.

## Experiment and dataset claims

| Key | Evidence |
| --- | --- |
| `experimentcode` | Numerical source revision `4091828055efe2b13eefb3d59bc8756474ed5b2c`, published condition CSVs, reproduced output records, current paper tables and generation script |
| `laboratoryarchive` | Supplied `Data4Osinchuk.zip`: dated acquisition journals, ODS/July robot tables, photographs, and the MATLAB `Rz Ry Rx` conversion example |
| `lectureplan` | User-supplied screenshots at 12:33, 14:01, 14:23, 14:33, 16:20 and 16:29; supplied on 19 November 2026, with recording date not established |

Simulation camera/target values, random distributions, noise levels, validity rules and error metrics are experiment definitions, not manufacturer specifications. Numeric result claims come from the recorded CSVs. The pose and replay angle formula is the `atan2` expression in `pose_error`, matching the code rather than the old manuscript's equivalent `acos` presentation.

The screenshot camera rotation/translation is distinguished from the actual generic benchmark: the centres agree and orientations differ by six degrees. The replay uses a full-data nominal fit only to define its synthetic world; held-out scoring refits everything within each training fold. The chapter states that literal reproduction of all handwritten numerical camera parameters has not been performed.

June's eight decimal corrections are explicitly inferred. P47/P48 duplication was verified by image bytes. The circular-target unit grid supports only an angle-based check. The naive row-order comparison has a detection-filtering issue, and the alternate 12.997-degree result is labelled as a separate audit rather than silently replacing the current script's 13.989-degree output.

## Recorded outputs and manuscript locations

| Recorded evidence | Manuscript use |
| --- | --- |
| `results/poses/summary.csv`, `results/pixels/summary.csv` | Controlled results, failure totals, sensitivity figure and all 270 condition rows in the appendix |
| `results/laboratory_2026-11-30/summary.csv` | Replay low-noise table, pose-count figure and all 60 replay condition rows |
| `results/laboratory_2026-11-30/held_out.csv`, `june_held_out.csv` | 165 held-out predictions, recomputed ten-row real summary, laboratory result table and figure |
| `results/laboratory_2026-11-30/june_corrections.csv` | Complete eight-entry correction table |
| `results/laboratory_2026-11-30/geometry_metadata.json` | Full July nominal intrinsics, distortion, camera/mount transforms and fit pose IDs |
| `docs/reproducibility-check.md` | Rerun scope, source revision, exact numerical comparison and geometric checks |

The title, declaration, personal preface, research objective and conclusions are author statements. Sources do not establish laboratory accuracy that was not measured. Wikipedia, the former unused foundation citations and drafting instructions do not appear in the shortened manuscript.


## Current laboratory run and quotations

The new key `laboratoryrun` identifies the user's completed local-run outputs supplied on 30 November, with original CSV hashes in `results/laboratory_2026-11-30/provenance.json`. Its 6,000 replay rows were audited against all 60 supplied summaries. The builder derives arithmetic means and maxima without removing outliers. Older files in `results/thesis/` are retained separately and are not combined with this run. Exact local runtime versions and a source snapshot were not recorded, so the historical pinned-environment rerun is not presented as a rerun of these exact bytes.

At high noise and 20 poses, Daniilidis has mean 3436.6375 mm, median 4.72465 mm, P95 11.47864 mm and maximum 181775.2019 mm. Four estimates exceed the descriptive 100 mm threshold. All are accepted finite outputs. These facts explain the revised conclusion: Park/Horaud are a stronger starting point for high-noise mean position error, whereas Daniilidis has the lowest low-noise means and held-out image medians. Real-image consistency is not independent absolute accuracy.

`hamming1962` cites the author's 1962 chapter reprint in Computers and Automation, p. 8 (ten quoted words, capitalization/punctuation normalized). `brooks1991` cites Section 1 of the author-hosted manuscript (eleven quoted words). Both quotations are contextual observations, not evidence for the numerical ranking.
