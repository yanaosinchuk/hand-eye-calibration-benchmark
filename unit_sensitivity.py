"""Compare mm, cm and m on the same synthetic recorded-trajectory replay.

Run directly in PyCharm, or: python unit_sensitivity.py --trials 100
Requires benchmark.py, NumPy, OpenCV, and the saved laboratory geometry.
No photographs, new dependencies or changes to the existing experiments are needed.
"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import platform

import cv2
import numpy as np

from benchmark import METHODS, POSE_NOISE, PIXEL_NOISE
from benchmark import inverse, noisy_pose, pose_error, solve_handeye, transform, write_csv


ROOT = Path(__file__).resolve().parent
UNITS = {"mm": 1.0, "cm": 10.0, "m": 1000.0}  # Millimetres per selected unit.
BOARD_MM = np.array([(12*x, 12*y, 0) for y in range(8) for x in range(11)],
                    dtype=np.float64)


def scale_poses(poses, mm_per_unit):
    """Change translation units without changing rotations or the input array."""
    result = np.array(poses, dtype=np.float64, copy=True)
    result[..., :3, 3] /= mm_per_unit
    return result


def target_poses(pixels, k, distortion, mm_per_unit):
    """PnP with the same pixels and a board expressed in the selected unit."""
    board = BOARD_MM / mm_per_unit
    poses = []
    for points in pixels:
        ok, rotation, translation = cv2.solvePnP(
            board, np.ascontiguousarray(points, dtype=np.float64), k, distortion,
            flags=cv2.SOLVEPNP_ITERATIVE)
        if not ok:
            raise ValueError("PnP did not converge")
        pose = transform(rotation, translation.ravel())
        if not np.isfinite(pose).all():
            raise ValueError("PnP returned nonfinite values")
        poses.append(pose)
    return np.array(poses)


def load_geometry(path):
    """Read the original millimetre geometry; do not fit photographs again."""
    with np.load(path, allow_pickle=False) as archive:
        geometry = {key: np.array(archive[key], dtype=np.float64, copy=True)
                    for key in ("base_gripper", "synthetic_camera", "synthetic_mount",
                                "K", "distortion")}
    g, y, mount = (geometry[key] for key in
                   ("base_gripper", "synthetic_camera", "synthetic_mount"))
    if g.ndim != 3 or g.shape[1:] != (4, 4) or y.shape != (4, 4) or mount.shape != (4, 4):
        raise ValueError("Expected N robot poses and two 4-by-4 reference transforms")
    if geometry["K"].shape != (3, 3) or not all(np.isfinite(v).all() for v in geometry.values()):
        raise ValueError("Invalid camera parameters or nonfinite geometry")
    for pose in [*g, y, mount]:
        rotation = pose[:3, :3]
        if (not np.allclose(pose[3], [0, 0, 0, 1]) or
                not np.allclose(rotation.T @ rotation, np.eye(3), atol=1e-6) or
                not np.isclose(np.linalg.det(rotation), 1, atol=1e-6)):
            raise ValueError("Geometry contains an invalid rigid transformation")
    if np.array_equal(y, np.eye(4)):
        raise ValueError("The benchmark identity-fallback check requires nonidentity truth")
    ideal = []
    for pose in g:
        target = inverse(y) @ pose @ mount
        if np.any((BOARD_MM @ target[:3, :3].T + target[:3, 3])[:, 2] <= 0):
            raise ValueError("Nominal target is behind the camera")
        ideal.append(cv2.projectPoints(BOARD_MM, cv2.Rodrigues(target[:3, :3])[0],
                                      target[:3, 3], geometry["K"], geometry["distortion"])[0])
    return geometry, np.array(ideal)


def summarize(records, large_error_mm):
    """Keep failures and finite extreme estimates visible, alongside typical errors."""
    groups = defaultdict(list)
    for row in records:
        groups[row["stage"], row["poses"], row["noise"], row["method"], row["unit"]].append(row)
    summaries = []
    for (stage, count, noise, method, unit), rows in groups.items():
        valid = [row for row in rows if row["status"] == "ok"]
        result = dict(stage=stage, poses=count, noise=noise, method=method, unit=unit,
                      trials=len(rows), successes=len(valid), failures=len(rows)-len(valid),
                      large_error_threshold_mm=large_error_mm,
                      large_errors=sum(row["translation_mm"] > large_error_mm for row in valid))
        for field, suffix in (("translation_mm", "mm"), ("rotation_deg", "deg")):
            values = [row[field] for row in valid]
            for label, fn in (("mean", np.mean), ("median", np.median),
                              ("p95", lambda a: np.percentile(a, 95)), ("max", np.max)):
                result[f"{label}_{suffix}"] = float(fn(values)) if values else None
        paired = [r for r in valid if r["baseline_error_mm"] is not None]
        result["paired_successes_with_mm"] = len(paired)
        result["better_than_mm"] = sum(r["translation_mm"] < r["baseline_error_mm"]-1e-6 for r in paired)
        result["worse_than_mm"] = sum(r["translation_mm"] > r["baseline_error_mm"]+1e-6 for r in paired)
        result["equivalent_to_mm"] = len(paired)-result["better_than_mm"]-result["worse_than_mm"]
        for suffix in ("mm", "deg"):
            differences = [r[f"change_from_mm_{suffix}"] for r in paired]
            result[f"max_change_from_mm_{suffix}"] = max(differences) if differences else None
        summaries.append(result)
    return summaries


def make_report(summaries, args):
    """Compare units within each physical condition; never pool different noise levels."""
    lines = ["# Length-unit sensitivity on the recorded robot trajectory", "",
             f"Trials: {args.trials}; seed: {args.seed}. All position errors below are in mm.", "",
             "The physical measurements and noise are identical across units. This tests the",
             "unit used for calculations, not whether physical measurements become more precise.", "",
             "- **solver**: estimate target poses once in mm, then rescale both robot and target",
             "  translations before hand-eye calibration. This isolates the hand-eye solver.",
             "- **pipeline**: also express target points in the selected unit and repeat PnP",
             "  using the same image coordinates. Intrinsics and distortion remain fixed.", "",
             "The reference is the saved synthetic camera/mount, not independently surveyed",
             "laboratory truth. Float64 board/feature coordinates are used throughout; this",
             "is a new paired experiment, not a byte-for-byte reproduction of older trials.", "",
             "Unit sensitivity may reflect changed rotation/translation weighting as well as",
             "floating-point effects. It is not by itself proof of improved numerical stability.", "",
             "The last column selects the lowest mean translation error among units with the",
             "fewest failures. Differences within 1e-6 mm + 1e-6 relative are treated as ties.",
             "This is a position-based comparison; also inspect rotation errors, P95, maximum",
             "and failure counts in summary.csv before choosing a unit for an application.",
             f"Errors above {args.large_error_mm:g} mm are counted separately without clipping;",
             "that threshold is descriptive, not an engineering acceptance limit.", ""]
    conditions = dict.fromkeys((r["stage"], r["poses"], r["noise"]) for r in summaries)
    for stage, count, noise in conditions:
        lines += [f"## {stage}: {count} poses, {noise} noise", "",
                  "| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |",
                  "| --- | ---: | ---: | ---: | --- |"]
        for method in METHODS:
            rows = [next(r for r in summaries if (r["stage"], r["poses"], r["noise"], r["method"], r["unit"])
                         == (stage, count, noise, method, unit)) for unit in UNITS]
            eligible = [r for r in rows if r["mean_mm"] is not None]
            if eligible:
                fewest = min(r["failures"] for r in eligible)
                eligible = [r for r in eligible if r["failures"] == fewest]
                best = min(r["mean_mm"] for r in eligible)
                winners = ", ".join(r["unit"] for r in eligible
                                    if np.isclose(r["mean_mm"], best, rtol=1e-6, atol=1e-6))
            else:
                winners = "No successful estimates"
            cells = [f"{r['mean_mm']:.6g} / {r['failures']}" if r["mean_mm"] is not None
                     else f"n/a / {r['failures']}" for r in rows]
            lines.append("| " + " | ".join([method, *cells, winners]) + " |")
        lines.append("")
    lines += ["## Reading the saved files", "",
              "- trials.csv: every attempt, errors in mm/degrees, status, and paired differences from mm.",
              "- summary.csv: means, medians, P95, maxima, failures, large errors and paired comparisons.",
              "- metadata.json: runtime versions, settings and input/source hashes.",
              "A failure has blank errors and remains in the failure count. Summary error statistics",
              "use successful estimates only. Paired comparisons require success in both units.", ""]
    return "\n".join(lines)


def run(args):
    geometry, pixels = load_geometry(args.geometry)
    g, truth = geometry["base_gripper"], geometry["synthetic_camera"]
    if any(n < 3 or n > len(g) for n in args.poses):
        raise ValueError(f"--poses must be between 3 and {len(g)}")
    stages = ("solver", "pipeline") if args.stage == "both" else (args.stage,)
    args.output.mkdir(parents=True, exist_ok=True)
    records = []
    for trial in range(args.trials):
        rng = np.random.default_rng(np.random.SeedSequence([args.seed, trial]))
        order = rng.permutation(len(g))
        robot_draws = rng.normal(size=(len(g), 6))
        image_draws = rng.normal(size=pixels.shape)
        for noise in args.noise:
            sd, sm = POSE_NOISE[noise]
            robot_mm = np.array([inverse(noisy_pose(p, draw, sd, sm))
                                 for p, draw in zip(g, robot_draws)])
            observed_pixels = pixels + PIXEL_NOISE[noise]*image_draws
            camera, observation_errors = {}, {}
            for unit, factor in UNITS.items():
                try:
                    camera[unit] = target_poses(observed_pixels, geometry["K"],
                                                geometry["distortion"], factor)
                except (ValueError, cv2.error) as exc:
                    camera[unit] = None
                    observation_errors[unit] = "PnP: " + str(exc).strip()
            for stage in stages:
                for count in args.poses:
                    idx = order[:count]
                    for method, code in METHODS.items():
                        baseline, baseline_error = None, None
                        for unit, factor in UNITS.items():
                            row = dict(stage=stage, seed=args.seed, trial=trial, poses=count,
                                       noise=noise, method=method, unit=unit, mm_per_unit=factor,
                                       status="ok", rotation_deg=None, translation_mm=None,
                                       baseline_error_mm=None, change_from_mm_deg=None,
                                       change_from_mm_mm=None)
                            source_unit = "mm" if stage == "solver" else unit
                            try:
                                if camera[source_unit] is None:
                                    raise ValueError(observation_errors[source_unit])
                                targets = (scale_poses(camera["mm"], factor)
                                           if stage == "solver" else camera[unit])
                                estimate = solve_handeye(scale_poses(robot_mm[idx], factor), targets[idx], code)
                                estimate[:3, 3] *= factor  # Always evaluate physical errors in mm.
                                deg, mm = pose_error(truth, estimate)
                                if not np.isfinite([deg, mm]).all():
                                    raise ValueError("Nonfinite error after conversion to mm")
                                row.update(rotation_deg=deg, translation_mm=mm)
                                if unit == "mm":
                                    baseline, baseline_error = estimate.copy(), mm
                                if baseline is not None:
                                    delta_deg, delta_mm = pose_error(baseline, estimate)
                                    row.update(baseline_error_mm=baseline_error,
                                               change_from_mm_deg=delta_deg,
                                               change_from_mm_mm=delta_mm)
                            except (ValueError, cv2.error) as exc:
                                row["status"] = str(exc).strip()
                            records.append(row)
        if (trial+1) % 10 == 0 or trial+1 == args.trials:
            print(f"Completed {trial+1}/{args.trials} paired trials", flush=True)
    summaries = summarize(records, args.large_error_mm)
    write_csv(args.output / "trials.csv", records)
    write_csv(args.output / "summary.csv", summaries)
    (args.output / "report.md").write_text(make_report(summaries, args), encoding="utf-8")
    metadata = dict(python=platform.python_version(), numpy=np.__version__, opencv=cv2.__version__,
                    seed=args.seed, trials=args.trials, poses=args.poses, noise=args.noise,
                    stages=stages, mm_per_unit=UNITS, geometry=str(args.geometry.resolve()),
                    geometry_sha256=hashlib.sha256(args.geometry.read_bytes()).hexdigest(),
                    script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                    benchmark_sha256=hashlib.sha256((ROOT / "benchmark.py").read_bytes()).hexdigest(),
                    attempts=len(records), summary_rows=len(summaries),
                    noise_rotation_deg={k: POSE_NOISE[k][0] for k in args.noise},
                    noise_translation_mm={k: POSE_NOISE[k][1] for k in args.noise},
                    noise_image_px={k: PIXEL_NOISE[k] for k in args.noise},
                    large_error_threshold_mm=args.large_error_mm,
                    reference="Saved nominal geometry is synthetic truth only",
                    scope="Recorded-trajectory replay; fixed intrinsics; no photograph refitting")
    (args.output / "metadata.json").write_text(json.dumps(metadata, indent=2)+"\n", encoding="utf-8")
    print(f"Saved {len(records):,} attempts and {len(summaries)} summary rows to {args.output.resolve()}")
    print("Read report.md for the comparison; summary.csv also includes rotation and tail errors.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--geometry", type=Path,
                        default=ROOT / "results/laboratory_2026-11-30/geometry.npz")
    parser.add_argument("--output", type=Path, default=ROOT / "outputs/unit_sensitivity")
    parser.add_argument("--trials", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--poses", type=int, nargs="+", default=[8, 12, 16, 20])
    parser.add_argument("--noise", choices=list(POSE_NOISE), nargs="+", default=list(POSE_NOISE))
    parser.add_argument("--stage", choices=["solver", "pipeline", "both"], default="both")
    parser.add_argument("--large-error-mm", type=float, default=100.0)
    args = parser.parse_args()
    if args.trials < 1 or args.seed < 0 or not np.isfinite(args.large_error_mm) or args.large_error_mm <= 0:
        parser.error("Use positive trials/threshold and a nonnegative seed")
    if len(set(args.poses)) != len(args.poses) or len(set(args.noise)) != len(args.noise):
        parser.error("--poses and --noise must not contain duplicates")
    if not args.geometry.is_file():
        parser.error(f"Geometry not found: {args.geometry}. Use --geometry path/to/geometry.npz")
    try:
        run(args)
    except (ValueError, cv2.error) as exc:
        parser.exit(1, f"Input/observation error: {exc}\n")


if __name__ == "__main__":
    main()
