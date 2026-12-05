# Laboratory output record supplied on 30 November 2026

These are the user's completed local-run outputs, used in the updated thesis. They are separate from the older reference outputs in `results/thesis/`. Do not concatenate the two records as independent repetitions.

| File | Meaning |
| --- | --- |
| `simulation.csv` | All 6,000 individual replay attempts: 100 trials, four pose counts, three noise levels, five methods. |
| `summary.csv` | Original supplied medians, P95 values and rejection counts; not rewritten by the paper builder. |
| `summary_statistics.csv` | Derived means, maxima and illustrative counts above 100 mm, alongside the supplied summaries. |
| `held_out.csv` | 90 July predictions: 18 held-out views times five methods. |
| `june_held_out.csv` | 75 June predictions: 15 held-out views times five methods. |
| `real_summary.csv` | Medians and P95 values rebuilt from the 165 per-view predictions. |
| `june_corrections.csv` | Eight inferred decimal corrections; these need confirmation against controller records. |
| `geometry_metadata.json` | Nominal parameters extracted from the supplied `geometry.npz`; not independently measured physical truth. |
| `geometry.npz` | Original supplied NumPy archive containing robot poses, detected corners and nominal camera/mount parameters. |
| `provenance.json` | Original source hashes, seed, record date and runtime/source-snapshot limitations. |

`python scripts/build_paper_results.py` checks the complete trial-key set, finite accepted errors, and all supplied median/P95/failure summaries before generating tables. It never removes or clips finite outliers. All 6,000 statuses in this run are `ok`; this denotes a returned accepted transform, not satisfactory accuracy.

The original CSV bytes are preserved. Python, NumPy and OpenCV versions were not embedded in these files. The nominal geometry matches the laboratory pipeline, but no exact local Python-source snapshot accompanied the outputs. The earlier pinned-environment rerun record therefore must not be used as evidence that these exact bytes were rerun in that environment.

The reported `above_100_mm` threshold describes a distribution tail. It is not a task-specific acceptance threshold and is not used to exclude any result from a mean or percentile.
