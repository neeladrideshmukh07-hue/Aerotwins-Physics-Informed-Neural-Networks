
from pathlib import Path
import json
import sys

import numpy as np
import pandas as pd
import trimesh
import matplotlib.pyplot as plt
from scipy.spatial import cKDTree


# ---------------------------------------------------------
# AEROTWIN WEEK 2 - SAMPLING REGION VALIDATION
# ---------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
GENERATED_DIR = BASE_DIR / "generated"
GENERATED_DIR.mkdir(exist_ok=True)

TURBINE_PATH = Path(
    r"C:\Users\Public\aerotwin_turbine_geometry_repaired.stl"
)

GLOBAL_FILE = GENERATED_DIR / "global_collocation_points.npy"
NEAR_FILE = GENERATED_DIR / "near_blade_collocation_points.npy"
WAKE_FILE = GENERATED_DIR / "wake_collocation_points.npy"

D = 5.5

DOMAIN = {
    "x_min": -27.5,
    "x_max": 27.5,
    "y_min": -27.5,
    "y_max": 82.5,
    "z_min": -27.5,
    "z_max": 27.5,
}

WAKE_Y_MIN = 0.5 * D
WAKE_Y_MAX = 10.0 * D

EXPECTED_COUNTS = {
    "global": 20000,
    "near_blade": 10000,
    "wake": 20000,
}

# Near-surface distance bands, in model units.
DISTANCE_BANDS = [
    ("Very close: 0-0.15", 0.0, 0.15),
    ("Close: 0.15-0.35", 0.15, 0.35),
    ("Intermediate: 0.35-0.70", 0.35, 0.70),
    ("Outer: 0.70-1.15", 0.70, 1.15),
]

DISTANCE_BATCH_SIZE = 500


def load_points(path, label):
    if not path.exists():
        raise FileNotFoundError(f"Missing {label} dataset: {path}")

    points = np.load(path)

    if points.ndim != 2 or points.shape[1] != 3:
        raise ValueError(
            f"{label} dataset must have shape (N, 3). "
            f"Current shape: {points.shape}"
        )

    if not np.isfinite(points).all():
        raise ValueError(f"{label} dataset contains NaN or infinity.")

    return points.astype(np.float64)


def check_domain(points):
    checks = {
        "x": (
            points[:, 0] >= DOMAIN["x_min"]
        ) & (
            points[:, 0] <= DOMAIN["x_max"]
        ),
        "y": (
            points[:, 1] >= DOMAIN["y_min"]
        ) & (
            points[:, 1] <= DOMAIN["y_max"]
        ),
        "z": (
            points[:, 2] >= DOMAIN["z_min"]
        ) & (
            points[:, 2] <= DOMAIN["z_max"]
        ),
    }

    inside = checks["x"] & checks["y"] & checks["z"]

    return int(inside.sum()), int((~inside).sum())


def nearest_surface_distances(mesh, points):
    """
    Calculate point-to-triangle-surface distances in batches.
    Uses Trimesh's nearest-surface query.
    """
    distances = []

    for start in range(0, len(points), DISTANCE_BATCH_SIZE):
        batch = points[start:start + DISTANCE_BATCH_SIZE]

        closest_points, batch_distances, triangle_ids = (
            trimesh.proximity.closest_point(mesh, batch)
        )

        distances.append(batch_distances)

        print(
            f"Surface distance check: "
            f"{min(start + len(batch), len(points))}/{len(points)}",
            end="\r",
        )

    print()
    return np.concatenate(distances)


def validate_near_blade(mesh, points):
    print("\nMeasuring near-blade distance from turbine surface...")
    distances = nearest_surface_distances(mesh, points)

    band_results = []

    for label, lower, upper in DISTANCE_BANDS:
        if lower == 0:
            mask = (distances >= lower) & (distances <= upper)
        else:
            mask = (distances > lower) & (distances <= upper)

        count = int(mask.sum())
        percentage = count / len(points) * 100

        band_results.append({
            "band": label,
            "minimum_distance": lower,
            "maximum_distance": upper,
            "point_count": count,
            "percentage": round(percentage, 3),
        })

    stats = {
        "minimum": float(distances.min()),
        "maximum": float(distances.max()),
        "mean": float(distances.mean()),
        "median": float(np.median(distances)),
        "std": float(distances.std()),
        "p05": float(np.percentile(distances, 5)),
        "p95": float(np.percentile(distances, 95)),
        "within_0_15": int((distances <= 0.15).sum()),
        "within_0_35": int((distances <= 0.35).sum()),
        "within_0_70": int((distances <= 0.70).sum()),
        "within_1_15": int((distances <= 1.15).sum()),
    }

    return distances, stats, band_results


def analyze_wake(points):
    print("\nAnalyzing wake-region coverage...")

    y = points[:, 1]
    x = points[:, 0]
    z = points[:, 2]

    in_wake = (
        (y >= WAKE_Y_MIN)
        & (y <= WAKE_Y_MAX)
    )

    wake_points = points[in_wake]

    # Ten equal bins strictly inside the intended wake interval.
    y_edges = np.linspace(WAKE_Y_MIN, WAKE_Y_MAX, 11)
    y_counts, _ = np.histogram(wake_points[:, 1], bins=y_edges)

    x_edges = np.linspace(-1.5 * D, 1.5 * D, 7)
    z_edges = np.linspace(-1.5 * D, 1.5 * D, 7)

    x_counts, _ = np.histogram(wake_points[:, 0], bins=x_edges)
    z_counts, _ = np.histogram(wake_points[:, 2], bins=z_edges)

    return {
        "wake_points_inside_expected_y_range": int(in_wake.sum()),
        "wake_points_outside_expected_y_range": int((~in_wake).sum()),
        "wake_y_min": float(y.min()),
        "wake_y_max": float(y.max()),
        "expected_y_min": float(WAKE_Y_MIN),
        "expected_y_max": float(WAKE_Y_MAX),
        "y_bin_edges": y_edges.tolist(),
        "y_bin_counts": y_counts.tolist(),
        "x_bin_edges": x_edges.tolist(),
        "x_bin_counts": x_counts.tolist(),
        "z_bin_edges": z_edges.tolist(),
        "z_bin_counts": z_counts.tolist(),
        "empty_y_bins": int((y_counts == 0).sum()),
        "empty_x_bins": int((x_counts == 0).sum()),
        "empty_z_bins": int((z_counts == 0).sum()),
    }


def analyze_global_coverage(points):
    print("\nAnalyzing global-domain coverage...")

    # 5 x 10 x 5 spatial grid over the complete domain.
    x_edges = np.linspace(DOMAIN["x_min"], DOMAIN["x_max"], 6)
    y_edges = np.linspace(DOMAIN["y_min"], DOMAIN["y_max"], 11)
    z_edges = np.linspace(DOMAIN["z_min"], DOMAIN["z_max"], 6)

    histogram, _ = np.histogramdd(
        points,
        bins=(x_edges, y_edges, z_edges),
    )

    occupied = int(np.count_nonzero(histogram))
    total_cells = int(histogram.size)

    return {
        "grid_shape": list(histogram.shape),
        "total_grid_cells": total_cells,
        "occupied_grid_cells": occupied,
        "empty_grid_cells": total_cells - occupied,
        "occupied_cell_percentage": round(
            occupied / total_cells * 100, 3
        ),
        "minimum_points_per_occupied_cell": int(
            histogram[histogram > 0].min()
        ) if occupied else 0,
        "maximum_points_per_cell": int(histogram.max()),
    }


def save_distance_plot(distances):
    plt.figure(figsize=(10, 6))
    plt.hist(distances, bins=50, edgecolor="black")
    plt.axvline(0.15, linestyle="--", label="0.15")
    plt.axvline(0.35, linestyle="--", label="0.35")
    plt.axvline(0.70, linestyle="--", label="0.70")
    plt.xlabel("Nearest turbine surface distance")
    plt.ylabel("Number of points")
    plt.title("Near-Blade Collocation Point Distance Distribution")
    plt.legend()
    plt.grid(alpha=0.25)
    plt.tight_layout()

    output = GENERATED_DIR / "near_blade_distance_validation.png"
    plt.savefig(output, dpi=300)
    plt.close()
    return output


def save_wake_plot(wake_report):
    counts = wake_report["y_bin_counts"]
    edges = wake_report["y_bin_edges"]

    labels = [
        f"{edges[i]:.1f} to {edges[i + 1]:.1f}"
        for i in range(len(counts))
    ]

    plt.figure(figsize=(12, 6))
    plt.bar(labels, counts, edgecolor="black")
    plt.xlabel("Wake Y-coordinate interval")
    plt.ylabel("Number of points")
    plt.title("Wake Collocation Point Coverage")
    plt.xticks(rotation=35, ha="right")
    plt.grid(axis="y", alpha=0.25)
    plt.tight_layout()

    output = GENERATED_DIR / "wake_y_coverage_validation.png"
    plt.savefig(output, dpi=300)
    plt.close()
    return output


def main():
    print("=" * 65)
    print("AEROTWIN WEEK 2 - SAMPLING REGION VALIDATION")
    print("=" * 65)

    global_points = load_points(GLOBAL_FILE, "Global")
    near_points = load_points(NEAR_FILE, "Near-blade")
    wake_points = load_points(WAKE_FILE, "Wake")

    datasets = {
        "global": global_points,
        "near_blade": near_points,
        "wake": wake_points,
    }

    report = {
        "project": "AeroTwin",
        "task": "Week 2 structured collocation sampling validation",
        "domain": DOMAIN,
        "characteristic_diameter": D,
        "airflow_direction": "+Y",
        "datasets": {},
    }

    overall_pass = True

    print("\nDATASET SUMMARY")
    print("-" * 65)

    for name, points in datasets.items():
        inside_count, outside_count = check_domain(points)
        unique_count = len(np.unique(points, axis=0))
        expected = EXPECTED_COUNTS[name]

        count_pass = len(points) == expected
        domain_pass = outside_count == 0
        unique_pass = unique_count == len(points)

        dataset_result = {
            "point_count": int(len(points)),
            "expected_point_count": expected,
            "unique_point_count": int(unique_count),
            "duplicate_count": int(len(points) - unique_count),
            "inside_domain_count": inside_count,
            "outside_domain_count": outside_count,
            "count_check": count_pass,
            "domain_check": domain_pass,
            "uniqueness_check": unique_pass,
        }

        report["datasets"][name] = dataset_result

        print(
            f"{name:12s}: {len(points):,} points | "
            f"unique {unique_count:,} | "
            f"outside domain {outside_count}"
        )

        if not (count_pass and domain_pass and unique_pass):
            overall_pass = False

    # Check exact duplicates across datasets.
    print("\nCROSS-REGION DUPLICATE CHECK")
    global_set = set(map(tuple, global_points))
    near_set = set(map(tuple, near_points))
    wake_set = set(map(tuple, wake_points))

    cross_duplicates = {
        "global_and_near_blade": len(global_set & near_set),
        "global_and_wake": len(global_set & wake_set),
        "near_blade_and_wake": len(near_set & wake_set),
    }

    report["cross_region_exact_duplicates"] = cross_duplicates

    for name, count in cross_duplicates.items():
        print(f"{name}: {count}")

    mesh = trimesh.load(TURBINE_PATH, force="mesh")

    if not mesh.is_watertight:
        raise ValueError("Turbine mesh is not watertight.")

    distances, distance_stats, distance_bands = (
        validate_near_blade(mesh, near_points)
    )

    report["near_blade_distance_statistics"] = distance_stats
    report["near_blade_distance_bands"] = distance_bands

    wake_report = analyze_wake(wake_points)
    report["wake_coverage"] = wake_report

    global_report = analyze_global_coverage(global_points)
    report["global_coverage"] = global_report

    # Sampling checks: these are screening criteria, not proof of
    # boundary-layer resolution or physical PINN suitability.
    near_distance_pass = (
        distance_stats["minimum"] > 0
        and distance_stats["maximum"] <= 1.15
    )

    wake_range_pass = (
        wake_report["wake_points_outside_expected_y_range"] == 0
        and wake_report["empty_y_bins"] == 0
    )

    global_coverage_pass = (
        global_report["occupied_cell_percentage"] >= 90
    )

    report["acceptance_checks"] = {
        "near_blade_distance_screen": near_distance_pass,
        "wake_y_coverage_screen": wake_range_pass,
        "global_grid_coverage_screen": global_coverage_pass,
    }

    overall_pass = (
        overall_pass
        and near_distance_pass
        and wake_range_pass
        and global_coverage_pass
    )

    report["overall_result"] = "PASS" if overall_pass else "REVIEW REQUIRED"

    distance_plot = save_distance_plot(distances)
    wake_plot = save_wake_plot(wake_report)

    report["generated_plots"] = [
        distance_plot.name,
        wake_plot.name,
    ]

    report_path = (
        GENERATED_DIR / "sampling_region_validation_report.json"
    )

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    bands_path = GENERATED_DIR / "near_blade_distance_bands.csv"
    pd.DataFrame(distance_bands).to_csv(bands_path, index=False)

    print("\nNEAR-BLADE DISTANCE BANDS")
    print("-" * 65)

    for item in distance_bands:
        print(
            f"{item['band']:24s}: "
            f"{item['point_count']:6,} "
            f"({item['percentage']:6.2f}%)"
        )

    print("\nFINAL ACCEPTANCE CHECKS")
    print("-" * 65)

    for name, passed in report["acceptance_checks"].items():
        print(f"{name:35s}: {'PASS' if passed else 'REVIEW'}")

    print("\nOVERALL RESULT:", report["overall_result"])
    print("Report:", report_path)
    print("Distance bands:", bands_path)
    print("Distance plot:", distance_plot)
    print("Wake plot:", wake_plot)
    print("=" * 65)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("\nVALIDATION FAILED")
        print(type(error).__name__ + ":", error)
        print(
            "\nIf the error mentions rtree or spatial indexing, "
            "run: python -m pip install rtree"
        )
        sys.exit(1)
