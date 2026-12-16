
from pathlib import Path
import json
from datetime import datetime, timezone

import numpy as np
import pandas as pd


# =========================================================
# AEROTWIN - WEEK 2 FINAL DATASET EXPORT
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
GENERATED_DIR = BASE_DIR / "generated"
GENERATED_DIR.mkdir(exist_ok=True)

INPUT_FILES = {
    "global": GENERATED_DIR / "global_collocation_points.npy",
    "near_blade": GENERATED_DIR / "near_blade_collocation_points.npy",
    "wake": GENERATED_DIR / "wake_collocation_points.npy",
    "boundary": GENERATED_DIR / "domain_boundary_points.csv",
}

OUTPUT_CSV = GENERATED_DIR / "final_collocation_dataset.csv"
OUTPUT_NPY = GENERATED_DIR / "final_collocation_points.npy"
OUTPUT_REPORT = GENERATED_DIR / "week2_final_dataset_report.json"

EXPECTED_INTERIOR = {
    "global": 20000,
    "near_blade": 10000,
    "wake": 20000,
}

EXPECTED_BOUNDARY = {
    "inlet": 3136,
    "outlet": 3136,
    "x_min": 6216,
    "x_max": 6216,
    "z_min": 6216,
    "z_max": 6216,
}

DOMAIN = {
    "x_min": -27.5,
    "x_max": 27.5,
    "y_min": -27.5,
    "y_max": 82.5,
    "z_min": -27.5,
    "z_max": 27.5,
}

EXPECTED_TOTAL = 81136


def load_interior_dataset(name, path):
    if not path.exists():
        raise FileNotFoundError(f"Missing {name} file: {path}")

    points = np.load(path)

    if points.ndim != 2 or points.shape[1] != 3:
        raise ValueError(
            f"{name} must have shape (N, 3), got {points.shape}"
        )

    if not np.isfinite(points).all():
        raise ValueError(f"{name} contains NaN or infinite values.")

    expected = EXPECTED_INTERIOR[name]

    if len(points) != expected:
        raise ValueError(
            f"{name} count mismatch: expected {expected}, "
            f"found {len(points)}"
        )

    return points.astype(np.float64)


def load_boundary_dataset(path):
    if not path.exists():
        raise FileNotFoundError(f"Missing boundary file: {path}")

    df = pd.read_csv(path)

    required_columns = {"x", "y", "z", "boundary"}

    if not required_columns.issubset(df.columns):
        raise ValueError(
            "Boundary CSV must contain columns: "
            "x,y,z,boundary"
        )

    df = df[["x", "y", "z", "boundary"]].copy()

    if df[["x", "y", "z"]].isna().any().any():
        raise ValueError("Boundary coordinates contain missing values.")

    if df["boundary"].isna().any():
        raise ValueError("Boundary labels contain missing values.")

    if not np.isfinite(df[["x", "y", "z"]].to_numpy()).all():
        raise ValueError("Boundary coordinates contain NaN or infinity.")

    actual_counts = df["boundary"].value_counts().to_dict()

    for label, expected in EXPECTED_BOUNDARY.items():
        actual = int(actual_counts.get(label, 0))

        if actual != expected:
            raise ValueError(
                f"Boundary count mismatch for {label}: "
                f"expected {expected}, found {actual}"
            )

    unexpected_labels = (
        set(actual_counts.keys()) - set(EXPECTED_BOUNDARY.keys())
    )

    if unexpected_labels:
        raise ValueError(
            f"Unexpected boundary labels: {unexpected_labels}"
        )

    return df


def validate_domain(points):
    checks = (
        (points[:, 0] >= DOMAIN["x_min"])
        & (points[:, 0] <= DOMAIN["x_max"])
        & (points[:, 1] >= DOMAIN["y_min"])
        & (points[:, 1] <= DOMAIN["y_max"])
        & (points[:, 2] >= DOMAIN["z_min"])
        & (points[:, 2] <= DOMAIN["z_max"])
    )

    return int(checks.sum()), int((~checks).sum())


def main():
    print("=" * 65)
    print("AEROTWIN WEEK 2 - FINAL DATASET EXPORT")
    print("=" * 65)

    # -----------------------------------------------------
    # 1. Load the three interior datasets
    # -----------------------------------------------------

    interior_frames = []
    interior_coordinates = []

    print("\nLOADING INTERIOR DATASETS")
    print("-" * 65)

    for name, path in [
        ("global", INPUT_FILES["global"]),
        ("near_blade", INPUT_FILES["near_blade"]),
        ("wake", INPUT_FILES["wake"]),
    ]:
        points = load_interior_dataset(name, path)

        frame = pd.DataFrame(points, columns=["x", "y", "z"])
        frame["region"] = name
        frame["boundary"] = ""

        interior_frames.append(frame)
        interior_coordinates.append(points)

        print(f"{name:12s}: {len(points):,} points loaded")

    interior_df = pd.concat(interior_frames, ignore_index=True)
    interior_points = np.vstack(interior_coordinates)

    if len(interior_df) != 50000:
        raise ValueError(
            f"Expected 50,000 interior points, found {len(interior_df)}"
        )

    # -----------------------------------------------------
    # 2. Load boundary records
    # -----------------------------------------------------

    print("\nLOADING BOUNDARY DATASET")
    print("-" * 65)

    boundary_df = load_boundary_dataset(INPUT_FILES["boundary"])

    boundary_df["region"] = "boundary"
    boundary_df = boundary_df[
        ["x", "y", "z", "region", "boundary"]
    ]

    print(f"Boundary records: {len(boundary_df):,}")

    # -----------------------------------------------------
    # 3. Combine all datasets
    # -----------------------------------------------------

    final_df = pd.concat(
        [interior_df, boundary_df],
        ignore_index=True,
    )

    final_df = final_df[
        ["x", "y", "z", "region", "boundary"]
    ]

    if len(final_df) != EXPECTED_TOTAL:
        raise ValueError(
            f"Final record count mismatch: expected {EXPECTED_TOTAL}, "
            f"found {len(final_df)}"
        )

    # -----------------------------------------------------
    # 4. Validate coordinates
    # -----------------------------------------------------

    final_coordinates = final_df[
        ["x", "y", "z"]
    ].to_numpy(dtype=np.float64)

    if not np.isfinite(final_coordinates).all():
        raise ValueError("Final dataset contains invalid coordinates.")

    inside_count, outside_count = validate_domain(
        final_coordinates
    )

    if outside_count != 0:
        raise ValueError(
            f"{outside_count} final records are outside the domain."
        )

    # -----------------------------------------------------
    # 5. Validate interior uniqueness
    # -----------------------------------------------------

    interior_unique = len(
        np.unique(interior_points, axis=0)
    )

    if interior_unique != len(interior_points):
        raise ValueError("Duplicate coordinates found in interior data.")

    # Boundary records may repeat at shared edges and corners.
    boundary_coordinates = boundary_df[
        ["x", "y", "z"]
    ].to_numpy(dtype=np.float64)

    boundary_unique = len(
        np.unique(boundary_coordinates, axis=0)
    )

    boundary_repeated_records = (
        len(boundary_coordinates) - boundary_unique
    )

    # -----------------------------------------------------
    # 6. Save final outputs
    # -----------------------------------------------------

    final_df.to_csv(OUTPUT_CSV, index=False)

    np.save(
        OUTPUT_NPY,
        final_coordinates.astype(np.float32),
    )

    # -----------------------------------------------------
    # 7. Create final report
    # -----------------------------------------------------

    region_counts = {
        str(key): int(value)
        for key, value in final_df["region"].value_counts().items()
    }

    boundary_counts = {
        str(key): int(value)
        for key, value in boundary_df["boundary"].value_counts().items()
    }

    report = {
        "project": "AeroTwin",
        "week": 2,
        "task": "Final structured collocation dataset export",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "coordinate_system": {
            "rotor_plane": "XZ",
            "shaft_axis": "Y",
            "airflow_direction": "+Y",
            "domain": DOMAIN,
            "units": "Model units; physical scale not specified",
        },
        "dataset_summary": {
            "global_interior_points": 20000,
            "near_blade_interior_points": 10000,
            "wake_interior_points": 20000,
            "total_interior_points": 50000,
            "boundary_records": 31136,
            "total_records": len(final_df),
            "unique_interior_coordinates": interior_unique,
            "unique_boundary_coordinates": boundary_unique,
            "repeated_boundary_records_at_shared_faces": (
                boundary_repeated_records
            ),
            "coordinates_inside_domain": inside_count,
            "coordinates_outside_domain": outside_count,
        },
        "region_counts": region_counts,
        "boundary_label_counts": boundary_counts,
        "columns": [
            "x",
            "y",
            "z",
            "region",
            "boundary",
        ],
        "outputs": [
            OUTPUT_CSV.name,
            OUTPUT_NPY.name,
        ],
        "notes": [
            "Interior points are grouped as global, near_blade, and wake.",
            "Boundary records preserve their original face labels.",
            "Repeated boundary coordinates can occur at shared edges and corners.",
            "Boundary velocity and pressure values have not been assigned.",
            "This export is a collocation dataset, not a trained PINN result.",
        ],
        "validation": {
            "expected_total_records": EXPECTED_TOTAL,
            "actual_total_records": len(final_df),
            "interior_uniqueness": (
                interior_unique == len(interior_points)
            ),
            "all_coordinates_finite": bool(
                np.isfinite(final_coordinates).all()
            ),
            "all_coordinates_inside_domain": outside_count == 0,
            "boundary_counts_match": (
                boundary_counts == EXPECTED_BOUNDARY
            ),
            "result": "PASS",
        },
    }

    with open(OUTPUT_REPORT, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    # -----------------------------------------------------
    # 8. Print final summary
    # -----------------------------------------------------

    print("\nFINAL DATASET SUMMARY")
    print("-" * 65)

    for name, count in region_counts.items():
        print(f"{name:12s}: {count:,}")

    print("-" * 65)
    print(f"Total records: {len(final_df):,}")
    print(f"Interior unique coordinates: {interior_unique:,}")
    print(f"Boundary unique coordinates: {boundary_unique:,}")
    print(
        "Repeated boundary records at shared faces:",
        boundary_repeated_records,
    )
    print(f"Outside-domain records: {outside_count}")

    print("\nGENERATED FILES")
    print("-" * 65)
    print("CSV:", OUTPUT_CSV)
    print("NumPy:", OUTPUT_NPY)
    print("Report:", OUTPUT_REPORT)

    print("\nFINAL RESULT: PASS")
    print("=" * 65)


if __name__ == "__main__":
    main()
