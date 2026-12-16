
import os
import numpy as np
import trimesh
import matplotlib.pyplot as plt

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

STL_PATH = r"C:\Users\Public\aerotwin_turbine_geometry_repaired.stl"

OUTPUT_DIR = "generated"
TOTAL_POINTS = 10000
RANDOM_SEED = 42

# Airflow domain around turbine
# Turbine center is assumed to be at the origin.
DOMAIN_MIN = np.array([-4.0, -2.0, -4.0])
DOMAIN_MAX = np.array([4.0, 2.0, 4.0])

BATCH_SIZE = 20000

# --------------------------------------------------
# LOAD TURBINE GEOMETRY
# --------------------------------------------------

print("\n========== AEROTWIN AIRFLOW SAMPLING ==========")

if not os.path.exists(STL_PATH):
    raise FileNotFoundError(f"STL file not found: {STL_PATH}")

mesh = trimesh.load_mesh(STL_PATH, process=True)

print("Turbine STL loaded.")
print("Dimensions:", mesh.extents)
print("Components:", len(mesh.split(only_watertight=False)))

if not mesh.is_watertight:
    raise ValueError("Turbine mesh is not watertight.")

# --------------------------------------------------
# GENERATE AIRFLOW POINTS
# --------------------------------------------------

rng = np.random.default_rng(RANDOM_SEED)

accepted_points = []
accepted_count = 0
total_candidates = 0

print("\nGenerating airflow collocation points...")

while accepted_count < TOTAL_POINTS:

    candidates = rng.uniform(
        DOMAIN_MIN,
        DOMAIN_MAX,
        size=(BATCH_SIZE, 3)
    )

    # Determine which points are inside the turbine
    inside = mesh.contains(candidates)

    # Keep only points outside the turbine
    outside_points = candidates[~inside]

    remaining = TOTAL_POINTS - accepted_count
    selected = outside_points[:remaining]

    if len(selected) > 0:
        accepted_points.append(selected)
        accepted_count += len(selected)

    total_candidates += BATCH_SIZE

    print(
        f"Accepted: {accepted_count}/{TOTAL_POINTS} | "
        f"Candidates checked: {total_candidates}"
    )

    if total_candidates > 10000000 and accepted_count == 0:
        raise RuntimeError("No valid airflow points detected.")

# --------------------------------------------------
# SAVE DATASET
# --------------------------------------------------

points = np.vstack(accepted_points)

os.makedirs(OUTPUT_DIR, exist_ok=True)

npy_path = os.path.join(
    OUTPUT_DIR,
    "airflow_collocation_points.npy"
)

csv_path = os.path.join(
    OUTPUT_DIR,
    "airflow_collocation_points.csv"
)

np.save(npy_path, points)

np.savetxt(
    csv_path,
    points,
    delimiter=",",
    header="x,y,z",
    comments=""
)

# --------------------------------------------------
# VALIDATION
# --------------------------------------------------

print("\n========== DATA VALIDATION ==========")

print("Point count:", len(points))
print("Shape:", points.shape)
print("Missing values:", np.isnan(points).sum())
print("Duplicate points:", len(points) - len(np.unique(points, axis=0)))
print("Minimum coordinates:", points.min(axis=0))
print("Maximum coordinates:", points.max(axis=0))

# --------------------------------------------------
# VISUALIZATION
# --------------------------------------------------

print("\nCreating 3D visualization...")

fig = plt.figure(figsize=(10, 8))
ax = fig.add_subplot(111, projection="3d")

sample_size = min(5000, len(points))
ax.scatter(
    points[:sample_size, 0],
    points[:sample_size, 1],
    points[:sample_size, 2],
    s=2,
    alpha=0.35
)

ax.set_title("AeroTwin Airflow Collocation Points")
ax.set_xlabel("X")
ax.set_ylabel("Y")
ax.set_zlabel("Z")

plot_path = os.path.join(
    OUTPUT_DIR,
    "airflow_collocation_points.png"
)

plt.savefig(plot_path, dpi=200)
plt.show()

print("\n========== COMPLETED ==========")
print("NumPy file:", npy_path)
print("CSV file:", csv_path)
print("Plot file:", plot_path)
