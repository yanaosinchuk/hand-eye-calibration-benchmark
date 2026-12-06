"""Check robot/image pairing on the circular target using relative rotation angles."""
import argparse
from itertools import combinations
"""Check robot/image pairing on the circular target."""

import argparse
from itertools import combinations
from pathlib import Path
import re

import cv2
import numpy as np

from laboratory import ROOT, DataSource


SCRIPT_DIR = Path(__file__).resolve().parent
IMAGE_SIZE = (1371, 1003)
GRID_SIZE = (11, 11)


def rotation_angle(first, second):
    relative_rotation = first.T @ second
    rotation_vector = cv2.Rodrigues(relative_rotation)[0]
    return float(np.rad2deg(np.linalg.norm(rotation_vector)))


def list_source_files(source):
    """List relative file paths inside a folder or ZIP archive."""
    if source.archive is not None:
        return source.archive.namelist()

    return [
        path.relative_to(source.path).as_posix()
        for path in source.path.rglob("*")
        if path.is_file()
    ]


def compare(data_path):
    corners = []
    ids = []
    detected_positions = []

    pattern = re.compile(
        re.escape(ROOT) + r"run2_halcon/hal_p(\d+)\.png"
    )

    print(f"Data source: {data_path}", flush=True)

    with DataSource(data_path) as source:
        with source.open(ROOT + "denso_pos_data.txt") as handle:
            data = np.atleast_2d(np.loadtxt(handle))

        if data.shape[1] != 7:
            raise ValueError(
                "Robot pose table must contain seven columns: "
                "id, x, y, z, rx, ry, rz."
            )

        image_files = []

        for name in list_source_files(source):
            match = pattern.fullmatch(name)
            if match:
                image_files.append((int(match.group(1)), name))

        # Numeric order: hal_p2.png comes before hal_p10.png.
        image_files.sort(key=lambda item: item[0])

        if not image_files:
            raise FileNotFoundError(
                "No circular-target images found. Expected:\n"
                f"{data_path}\n"
                f"  {ROOT}run2_halcon/hal_p<number>.png"
            )

        print(
            f"Found {len(image_files)} circular-target images.",
            flush=True,
        )

        for position, (pid, name) in enumerate(image_files):
            print(
                f"Detecting grid {position + 1}/{len(image_files)}: "
                f"{name}",
                flush=True,
            )

            frame = cv2.imdecode(
                np.frombuffer(source.read(name), np.uint8),
                cv2.IMREAD_GRAYSCALE,
            )

            if frame is None:
                raise ValueError(f"Could not decode image: {name}")

            resized = cv2.resize(
                frame,
                IMAGE_SIZE,
                interpolation=cv2.INTER_AREA,
            )

            ok, points = cv2.findCirclesGrid(
                resized,
                GRID_SIZE,
                flags=(
                    cv2.CALIB_CB_SYMMETRIC_GRID
                    | cv2.CALIB_CB_CLUSTERING
                ),
            )

            if ok:
                ids.append(pid)
                corners.append(points)
                detected_positions.append(position)
            else:
                print(
                    f"  Grid not detected; skipping {name}",
                    flush=True,
                )

    if len(ids) < 3:
        raise ValueError(
            f"Only {len(ids)} grids detected. "
            "At least three are needed."
        )

    print(
        f"\nDetected grids: {len(ids)}/{len(image_files)}",
        flush=True,
    )
    print("Calibrating camera...", flush=True)

    # Unit spacing suffices here because only rotations are compared.
    grid = np.float32([
        (x, y, 0)
        for y in range(GRID_SIZE[1])
        for x in range(GRID_SIZE[0])
    ])

    rms, _, _, rotation_vectors, _ = cv2.calibrateCamera(
        [grid] * len(ids),
        corners,
        IMAGE_SIZE,
        None,
        None,
    )

    if not np.isfinite(rms):
        raise ValueError("Camera calibration returned an invalid RMS.")

    cameras = [
        cv2.Rodrigues(vector)[0]
        for vector in rotation_vectors
    ]

    if not all(np.isfinite(camera).all() for camera in cameras):
        raise ValueError("Camera calibration returned invalid rotations.")

    robots = {}
    row_ids = []

    for pid, _, _, _, rx, ry, rz in data:
        pid = int(pid)

        if pid in robots:
            raise ValueError(f"Duplicate robot pose ID: {pid}")

        rotations = [
            cv2.Rodrigues(axis * angle)[0]
            for axis, angle in zip(
                np.eye(3),
                np.deg2rad([rx, ry, rz]),
            )
        ]

        robots[pid] = (
            rotations[2] @ rotations[1] @ rotations[0]
        )
        row_ids.append(pid)

    print(f"Camera fitting RMS: {rms:.4f} pixels")
    print("\nRelative rotation-angle differences:")
    print("Smaller differences indicate better agreement.\n")

    candidates = []

    missing = sorted(set(ids) - set(robots))

    if missing:
        print(
            "Pose ID pairing unavailable. "
            f"Missing robot pose IDs: {missing}"
        )
    else:
        candidates.append(("pose ID", ids))

    # Pair all images in numeric filename order with table rows.
    # Preserve the original row positions when grid detection fails.
    if len(image_files) == len(row_ids):
        ordered_ids = [
            row_ids[position]
            for position in detected_positions
        ]
        candidates.append(("row order", ordered_ids))
    else:
        print(
            "Row-order comparison skipped: "
            f"{len(image_files)} images but "
            f"{len(row_ids)} robot rows."
        )

    if not candidates:
        raise ValueError(
            "No complete pairing hypothesis could be evaluated."
        )

    for label, keys in candidates:
        errors = np.array([
            abs(
                rotation_angle(robots[keys[i]], robots[keys[j]])
                - rotation_angle(cameras[i], cameras[j])
            )
            for i, j in combinations(range(len(ids)), 2)
        ])

        print(
            f"{label}: "
            f"median {np.median(errors):.3f}°, "
            f"maximum {np.max(errors):.3f}° "
            f"({len(errors)} image pairs)"
        )

    print(
        "\nFinished. This is a pairing diagnostic, "
        "not a comparison of the five hand-eye methods."
    )
    print(
        "Small angle differences support a pairing, "
        "but do not prove it is correct. "
        "Ambiguous ordering of a symmetric circle grid "
        "can also affect the results."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)

    parser.add_argument(
        "archive",
        type=Path,
        nargs="?",
        default=SCRIPT_DIR,
        help=(
            "Folder containing the extracted datasets, "
            "or a ZIP archive. Defaults to this script's folder."
        ),
    )

    args = parser.parse_args()
    compare(args.archive)
