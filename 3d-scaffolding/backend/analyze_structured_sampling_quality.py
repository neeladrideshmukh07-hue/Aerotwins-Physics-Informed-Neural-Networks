
import os
import json
import numpy as np
import pandas as pd
import trimesh
import matplotlib.pyplot as plt

# =====================================================
# AEROTWIN - STRUCTURED SAMPLING QUALITY ANALYSIS
# =====================================================

STL_PATH = r"C:\Users\Public\aerotwin_turbine_geometry_repaired.stl"
DATA_PATH = r"generated\structured_collocation_points.csv"
DOMAIN_PATH = r"generated\computational_domain.json"

OUTPUT_DIR = "generated"
BATCH_SIZE = 128

print("\n===== AEROTWIN SAMPLING QUALITY ANALYSIS =====")

# =====================================================
# LOAD INPUTS
# =====================================================

for path in [STL_PATH, DATA_PATH, DOMAIN_PATH]:
    if not os.path.exists(path):
        raise FileNotFoundError(path)

mesh = trimesh.load_mesh(STL_PATH, process=True)
data = pd.read_csv(DATA_PATH)

with open(DOMAIN_PATH, "r", encoding="utf-8") as f:
    config = json.load(f)

domain = config["domain"]

required = {"x", "y", "z", "region"}

if not required.issubset(data.columns):
    raise ValueError("Dataset columns are incomplete.")

points = data[["x", "y", "z"]].to_numpy(dtype=float)

datasets = {
    name: group[["x", "y", "z"]].to_numpy(dtype=float)
    for name, group in data.groupby("region")
}

expected_regions = {"global", "near_blade", "wake"}

if set(datasets) != expected_regions:
    raise ValueError("Unexpected sampling regions detected.")

print("Total points:", len(points))
print("Turbine faces:", len(mesh.faces))
print("Sampling regions:", list(datasets.keys()))

# =====================================================
# VALIDATION HELPERS
# =====================================================

def check_inside_chunked(query_points):
    results = []

    for start in range(0, len(query_points), BATCH_SIZE):
        batch = query_points[start:start + BATCH_SIZE]
        results.append(mesh.contains(batch))

        print(
            f"Geometry check: "
            f"{min(start + BATCH_SIZE, len(query_points))}"
            f"/{len(query_points)}"
        )

    return np.concatenate(results)


def check_domain(query_points):
    return (
        (query_points[:, 0] >= domain["x_min"])
        & (query_points[:, 0] <= domain["x_max"])
        & (query_points[:, 1] >= domain["y_inlet"])
        & (query_points[:, 1] <= domain["y_outlet"])
        & (query_points[:, 2] >= domain["z_min"])
        & (query_points[:, 2] <= domain["z_max"])
    )


# =====================================================
# 1. BASIC DATASET QUALITY
# =====================================================

print("\n--- 1. BASIC DATASET QUALITY ---")

finite = np.isfinite(points).all()
unique_count = len(np.unique(points, axis=0))
duplicate_count = len(points) - unique_count

print("Finite coordinates:", finite)
print("Total points:", len(points))
print("Unique coordinates:", unique_count)
print("Duplicate coordinates:", duplicate_count)

domain_valid = check_domain(points)

print("Points inside computational domain:", domain_valid.sum())
print("Points outside computational domain:", (~domain_valid).sum())

# =====================================================
# 2. GEOMETRY EXCLUSION
# =====================================================

print("\n--- 2. TURBINE GEOMETRY EXCLUSION ---")

inside = check_inside_chunked(points)

inside_count = int(inside.sum())

print("Points inside turbine:", inside_count)
print("Points outside turbine:", len(points) - inside_count)

# =====================================================
# 3. NEAR-BLADE DISTANCE ANALYSIS
# =====================================================

print("\n--- 3. NEAR-BLADE DISTANCE ANALYSIS ---")

near_points = datasets["near_blade"]

distances = []

for start in range(0, len(near_points), BATCH_SIZE):

    batch = near_points[start:start + BATCH_SIZE]

    # Closest surface point and distance
    _, distance, _ = trimesh.proximity.closest_point(
        mesh,
        batch
    )

    distances.append(distance)

    print(
        f"Near-blade distance: "
        f"{min(start + BATCH_SIZE, len(near_points))}"
        f"/{len(near_points)}"
    )

near_distances = np.concatenate(distances)

distance_stats = {
    "minimum": float(np.min(near_distances)),
    "maximum": float(np.max(near_distances)),
    "mean": float(np.mean(near_distances)),
    "median": float(np.median(near_distances)),
    "std": float(np.std(near_distances)),
    "p05": float(np.percentile(near_distances, 5)),
    "p95": float(np.percentile(near_distances, 95))
}

print("\nNear-blade distance statistics:")
for name, value in distance_stats.items():
    print(f"{name}: {value:.6f}")

# =====================================================
# 4. WAKE REGION COVERAGE
# =====================================================

print("\n--- 4. WAKE REGION COVERAGE ---")

wake_points = datasets["wake"]

wake_y = wake_points[:, 1]

wake_bins = np.linspace(
    domain["y_inlet"],
    domain["y_outlet"],
    12
)

wake_hist, wake_edges = np.histogram(
    wake_y,
    bins=wake_bins
)

for i, count in enumerate(wake_hist):
    print(
        f"Y range {wake_edges[i]:.2f} to "
        f"{wake_edges[i + 1]:.2f}: {count}"
    )

print("Wake Y minimum:", wake_y.min())
print("Wake Y maximum:", wake_y.max())

# =====================================================
# 5. SPATIAL DISTRIBUTION
# =====================================================

print("\n--- 5. SPATIAL DISTRIBUTION ---")

spatial_stats = {}

for name, region_points in datasets.items():

    stats = {}

    for axis, index in zip(["x", "y", "z"], range(3)):

        stats[axis] = {
            "min": float(region_points[:, index].min()),
            "max": float(region_points[:, index].max()),
            "mean": float(region_points[:, index].mean()),
            "std": float(region_points[:, index].std())
        }

    spatial_stats[name] = stats

    print(f"\n{name.upper()}")

    for axis, values in stats.items():
        print(
            f"{axis.upper()}: "
            f"min={values['min']:.3f}, "
            f"max={values['max']:.3f}, "
            f"mean={values['mean']:.3f}, "
            f"std={values['std']:.3f}"
        )

# =====================================================
# 6. CROSS-REGION DUPLICATES
# =====================================================

print("\n--- 6. CROSS-REGION OVERLAP ---")

region_names = ["global", "near_blade", "wake"]

overlap_report = {}

for i in range(len(region_names)):
    for j in range(i + 1, len(region_names)):

        first = region_names[i]
        second = region_names[j]

        first_set = set(map(tuple, datasets[first]))
        second_set = set(map(tuple, datasets[second]))

        overlap = len(first_set.intersection(second_set))

        key = f"{first}_and_{second}"
        overlap_report[key] = overlap

        print(key, ":", overlap)

# =====================================================
# 7. DISTANCE HISTOGRAM
# =====================================================

print("\nCreating near-blade distance histogram...")

plt.figure(figsize=(10, 6))

plt.hist(
    near_distances,
    bins=40,
    edgecolor="black",
    alpha=0.8
)

plt.xlabel("Distance from turbine surface")
plt.ylabel("Number of points")
plt.title("AeroTwin Near-Blade Distance Distribution")
plt.grid(alpha=0.25)

distance_plot = os.path.join(
    OUTPUT_DIR,
    "near_blade_distance_distribution.png"
)

plt.savefig(distance_plot, dpi=250, bbox_inches="tight")
plt.close()

# =====================================================
# 8. WAKE COVERAGE PLOT
# =====================================================

plt.figure(figsize=(10, 6))

plt.bar(
    range(len(wake_hist)),
    wake_hist,
    tick_label=[
        f"{wake_edges[i]:.0f}–{wake_edges[i + 1]:.0f}"
        for i in range(len(wake_hist))
    ]
)

plt.xlabel("Y-axis region")
plt.ylabel("Point count")
plt.title("AeroTwin Wake Region Coverage")
plt.xticks(rotation=35)
plt.grid(axis="y", alpha=0.25)

wake_plot = os.path.join(
    OUTPUT_DIR,
    "wake_region_coverage.png"
)

plt.savefig(wake_plot, dpi=250, bbox_inches="tight")
plt.close()

# =====================================================
# 9. FINAL REPORT
# =====================================================

report = {
    "project": "AeroTwin",
    "total_points": len(points),
    "unique_points": unique_count,
    "duplicate_points": duplicate_count,
    "finite_coordinates": bool(finite),
    "points_inside_domain": int(domain_valid.sum()),
    "points_outside_domain": int((~domain_valid).sum()),
    "points_inside_turbine": inside_count,
    "near_blade_distance": distance_stats,
    "wake_region": {
        "minimum_y": float(wake_y.min()),
        "maximum_y": float(wake_y.max()),
        "bin_counts": wake_hist.tolist()
    },
    "spatial_statistics": spatial_stats,
    "cross_region_overlap": overlap_report,
    "plots": [
        distance_plot,
        wake_plot
    ]
}

report_path = os.path.join(
    OUTPUT_DIR,
    "structured_sampling_quality_report.json"
)

with open(report_path, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=4)

# =====================================================
# SUMMARY
# =====================================================

print("\n==========================================")
print("SAMPLING QUALITY ANALYSIS COMPLETED")
print("==========================================")

print("Total points:", len(points))
print("Unique points:", unique_count)
print("Points inside turbine:", inside_count)
print("Points outside domain:", (~domain_valid).sum())

print("\nNear-blade mean distance:",
      distance_stats["mean"])

print("Wake Y range:",
      wake_y.min(), "to", wake_y.max())

print("\nReport:", report_path)
print("Distance plot:", distance_plot)
print("Wake plot:", wake_plot)

print("\nAnalysis completed.")
