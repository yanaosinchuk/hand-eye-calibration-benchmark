"""Laboratory calibration and simulation using a data folder or ZIP archive."""

import argparse
import io
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path
import zipfile

import cv2
import numpy as np

from benchmark import (
    METHODS,
    inverse,
    noisy_pose,
    pose_error,
    solve_handeye,
    transform,
    write_csv,
)


SCRIPT_DIR = Path(__file__).resolve().parent

GRID = (11, 8)
BOARD = np.float32([
    (12 * x, 12 * y, 0)
    for y in range(8)
    for x in range(11)
])
ROOT = "24_07_03_HandAugeHalcon/"


class DataSource:
    """Read laboratory files from an extracted folder or a ZIP archive."""

    def __init__(self, path):
        self.path = Path(path)
        self.archive = None

    def __enter__(self):
        if self.path.is_dir():
            return self

        if not self.path.is_file():
            raise FileNotFoundError(
                f"Data folder or ZIP archive not found: {self.path}"
            )

        self.archive = zipfile.ZipFile(self.path)
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        if self.archive is not None:
            self.archive.close()

    def read(self, name):
        if self.archive is not None:
            return self.archive.read(name)

        path = self.path / name
        if not path.is_file():
            raise FileNotFoundError(f"Required data file not found: {path}")

        return path.read_bytes()

    def open(self, name):
        if self.archive is not None:
            return self.archive.open(name)

        path = self.path / name
        if not path.is_file():
            raise FileNotFoundError(f"Required data file not found: {path}")

        return path.open("rb")


def june_poses(source):
    path = "24_06_21_HandAugeOpenCV/RobotPoses.ods"

    # An ODS spreadsheet is itself a ZIP container.
    with zipfile.ZipFile(io.BytesIO(source.read(path))) as ods:
        rows = ET.fromstring(
            ods.read("content.xml")
        ).findall(".//{*}table-row")

    values = np.array([
        [
            float("".join(cell.itertext()))
            for cell in row[:7]
        ]
        for row in rows[1:16]
    ])

    corrections = []

    for i, j in zip(*np.where(np.abs(values[:, 1:]) > 10000)):
        j += 1
        original = values[i, j]
        values[i, j] /= 1000

        corrections.append(dict(
            pose=int(values[i, 0]),
            column=("id", "x", "y", "z", "rx", "ry", "rz")[j],
            original=original,
            corrected=values[i, j],
        ))

    return values, corrections


def read_series(data_path, june=False):
    robots, corners, ids = [], [], []
    image_size = None

    with DataSource(data_path) as source:
        if june:
            poses = june_poses(source)[0]
        else:
            with source.open(ROOT + "denso_pos_data.txt") as handle:
                poses = np.loadtxt(handle)

        for pid, x, y, zpos, rx, ry, rz in poses:
            if june:
                name = (
                    f"24_06_21_HandAugeOpenCV/"
                    f"img{int(pid) - 39:02}.png"
                )
            else:
                name = ROOT + f"run1_opencv/img_p{int(pid)}.png"

            frame = cv2.imdecode(
                np.frombuffer(source.read(name), np.uint8),
                cv2.IMREAD_GRAYSCALE,
            )

            if frame is None:
                raise ValueError(f"Could not decode image: {name}")

            h, w = frame.shape

            if image_size is None:
                image_size = (w, h)
            elif image_size != (w, h):
                raise ValueError(
                    f"Inconsistent image size in {name}: "
                    f"expected {image_size}, got {(w, h)}"
                )

            small = cv2.resize(
                frame,
                (w // 3, h // 3),
                interpolation=cv2.INTER_AREA,
            )

            ok, points = cv2.findChessboardCorners(small, GRID)

            if not ok:
                raise ValueError(
                    f"Missing checkerboard corners in {name}"
                )

            points *= np.float32([
                w / small.shape[1],
                h / small.shape[0],
            ])

            points = cv2.cornerSubPix(
                frame,
                points,
                (7, 7),
                (-1, -1),
                (
                    cv2.TERM_CRITERIA_COUNT | cv2.TERM_CRITERIA_EPS,
                    40,
                    0.001,
                ),
            )

            corners.append(points)

            angles = np.deg2rad([rx, ry, rz])
            rotations = [
                cv2.Rodrigues(axis * angle)[0]
                for axis, angle in zip(np.eye(3), angles)
            ]

            robot = np.eye(4)
            robot[:3, :3] = (
                rotations[2] @ rotations[1] @ rotations[0]
            )
            robot[:3, 3] = [x, y, zpos]

            robots.append(robot)
            ids.append(int(pid))

    if not robots:
        raise ValueError("The dataset contains no robot poses.")

    return (
        np.array(robots),
        np.array(corners),
        ids,
        image_size,
    )


def camera_fit(corners, size):
    rms, k, d, rs, ts = cv2.calibrateCamera(
        [BOARD] * len(corners),
        list(corners),
        size,
        None,
        None,
    )

    targets = np.array([
        transform(r, t.ravel())
        for r, t in zip(rs, ts)
    ])

    return rms, k, d, targets


def target_pose(points, k, d):
    ok, r, t = cv2.solvePnP(BOARD, points, k, d)

    if not ok:
        raise ValueError("Target PnP failed")

    return transform(r, t.ravel())


def project(pose, k, d):
    return cv2.projectPoints(
        BOARD,
        cv2.Rodrigues(pose[:3, :3])[0],
        pose[:3, 3],
        k,
        d,
    )[0]


def mount_pose(robots, targets, camera):
    mounts = np.array([
        inverse(g) @ camera @ c
        for g, c in zip(robots, targets)
    ])

    u, _, vt = np.linalg.svd(
        mounts[:, :3, :3].mean(axis=0)
    )

    result = np.eye(4)
    result[:3, :3] = (
        u @ np.diag([1, 1, np.linalg.det(u @ vt)]) @ vt
    )
    result[:3, 3] = mounts[:, :3, 3].mean(axis=0)

    return result


def validate(g, corners, ids, size):
    ig = np.array([inverse(p) for p in g])
    real = []

    for i, pid in enumerate(ids):
        print(
            f"  Held-out pose {i + 1}/{len(ids)} "
            f"(ID {pid})",
            flush=True,
        )

        train = np.arange(len(ids)) != i
        _, kt, dt, ct = camera_fit(corners[train], size)
        observed = target_pose(corners[i], kt, dt)

        for method, code in METHODS.items():
            camera = solve_handeye(ig[train], ct, code)
            mount = mount_pose(g[train], ct, camera)
            prediction = inverse(camera) @ g[i] @ mount

            deg, mm = pose_error(observed, prediction)
            residual = project(prediction, kt, dt) - corners[i]
            px = np.sqrt(
                np.mean(np.sum(residual ** 2, axis=-1))
            )

            real.append(dict(
                pose=pid,
                method=method,
                rotation_deg=deg,
                translation_mm=mm,
                pixel_rmse=px,
            ))

    return real


def run(data_path, out, repetitions, seed):
    out.mkdir(parents=True, exist_ok=True)

    print(f"Data source: {data_path}", flush=True)
    print(f"Output folder: {out.resolve()}", flush=True)
    print("Reading July dataset and detecting corners...", flush=True)

    g, corners, ids, size = read_series(data_path)
    ig = np.array([inverse(p) for p in g])

    # Conflicting pose labels for byte-identical images.
    keep = ~np.isin(ids, [47, 48])

    print("Fitting camera and reference geometry...", flush=True)

    rms, k, d, targets = camera_fit(corners[keep], size)
    y = solve_handeye(ig[keep], targets, METHODS["Park"])
    x = mount_pose(g[keep], targets, y)

    np.savez(
        out / "geometry.npz",
        ids=ids,
        base_gripper=g,
        corners=corners,
        K=k,
        distortion=d,
        reprojection_rms=rms,
        synthetic_camera=y,
        synthetic_mount=x,
    )

    print("Validating July dataset...", flush=True)

    write_csv(
        out / "held_out.csv",
        validate(
            g[keep],
            corners[keep],
            np.array(ids)[keep],
            size,
        ),
    )

    print("Reading June dataset and detecting corners...", flush=True)

    june_g, june_points, june_ids, june_size = read_series(
        data_path,
        june=True,
    )

    print("Validating June dataset...", flush=True)

    write_csv(
        out / "june_held_out.csv",
        validate(june_g, june_points, june_ids, june_size),
    )

    with DataSource(data_path) as source:
        corrections = june_poses(source)[1]

    # Write a header even if no corrections were needed.
    if corrections:
        write_csv(out / "june_corrections.csv", corrections)
    else:
        (out / "june_corrections.csv").write_text(
            "pose,column,original,corrected\n",
            encoding="utf-8",
        )

    ideal = [
        inverse(y) @ pose @ x
        for pose in g
    ]

    pixels = np.array([
        project(p, k, d)
        for p in ideal
    ])

    records = []
    groups = defaultdict(list)

    print("Starting Monte Carlo simulation...", flush=True)

    for trial in range(repetitions):
        print(
            f"  Trial {trial + 1}/{repetitions}",
            flush=True,
        )

        rng = np.random.default_rng(
            np.random.SeedSequence([seed, trial])
        )

        order = rng.permutation(len(ids))
        robot_noise = rng.normal(size=(len(ids), 6))
        image_noise = rng.normal(size=corners.shape)

        for level, sd, sm, sp in [
            ("exact", 0, 0, 0),
            ("low", 0.1, 0.5, 0.25),
            ("high", 0.5, 2, 1),
        ]:
            robot = np.array([
                inverse(noisy_pose(p, draw, sd, sm))
                for p, draw in zip(g, robot_noise)
            ])

            cam = np.array([
                target_pose(p + sp * noise, k, d)
                for p, noise in zip(pixels, image_noise)
            ])

            for count in (8, 12, 16, 20):
                if count > len(ids):
                    raise ValueError(
                        f"Simulation requests {count} poses, "
                        f"but the dataset contains only {len(ids)}."
                    )

                idx = order[:count]

                for method, code in METHODS.items():
                    try:
                        est = solve_handeye(
                            robot[idx],
                            cam[idx],
                            code,
                        )
                        deg, mm = pose_error(y, est)
                        status = "ok"

                    except (ValueError, cv2.error) as exc:
                        deg = mm = None
                        status = str(exc)

                    records.append(dict(
                        trial=trial,
                        seed=seed,
                        poses=count,
                        noise=level,
                        method=method,
                        rotation_deg=deg,
                        translation_mm=mm,
                        status=status,
                    ))

                    groups[count, level, method].append(
                        (deg, mm) if status == "ok" else None
                    )

    write_csv(out / "simulation.csv", records)

    summary = []

    for (count, level, method), rows in groups.items():
        valid = [
            p for p in rows
            if p is not None
        ]

        if valid:
            med, tail = np.percentile(
                valid,
                [50, 95],
                axis=0,
            )
        else:
            med = tail = (None, None)

        summary.append(dict(
            poses=count,
            noise=level,
            method=method,
            failures=len(rows) - len(valid),
            median_deg=med[0],
            median_mm=med[1],
            p95_deg=tail[0],
            p95_mm=tail[1],
        ))

    write_csv(out / "summary.csv", summary)

    print(
        f"\nFinished. Results saved to:\n{out.resolve()}",
        flush=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)

    parser.add_argument(
        "archive",
        type=Path,
        nargs="?",
        default=SCRIPT_DIR,
        help=(
            "Folder containing extracted datasets, or a ZIP archive. "
            "Defaults to the folder containing laboratory.py."
        ),
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=SCRIPT_DIR / "outputs" / "laboratory",
    )
    parser.add_argument("--trials", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)

    args = parser.parse_args()

    if args.trials < 1 or args.seed < 0:
        parser.error(
            "Use positive trial count and nonnegative seed"
        )

    run(
        args.archive,
        args.output,
        args.trials,
        args.seed,
    )
