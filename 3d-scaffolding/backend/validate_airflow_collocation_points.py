
import os
import numpy as np
import trimesh

STL_PATH = r"C:\Users\Public\aerotwin_turbine_geometry_repaired.stl"
POINTS_PATH = r"generated\airflow_collocation_points.npy"

print("\n===== AIRFLOW COLLOCATION VALIDATION =====")

if not os.path.exists(STL_PATH):
    raise FileNotFoundError(STL_PATH)

if not os.path.exists(POINTS_PATH):
    raise FileNotFoundError(POINTS_PATH)

mesh = trimesh.load_mesh(STL_PATH, process=True)
points = np.load(POINTS_PATH)

print("\n--- DATASET INFORMATION ---")
print("Points:", len(points))
print("Shape:", points.shape)
print("Finite values:", np.isfinite(points).all())

if points.ndim != 2 or points.shape[1] != 3:
    raise ValueError("Dataset must have shape (N, 3).")

# Check points in batches to reduce memory usage
inside_count = 0
batch_size = 2000

print("\nChecking points against turbine geometry...")

for start in range(0, len(points), batch_size):
    batch = points[start:start + batch_size]
    inside = mesh.contains(batch)
    inside_count += int(np.count_nonzero(inside))

    print(
        f"Checked {min(start + batch_size, len(points))}"
        f"/{len(points)} points"
    )

outside_count = len(points) - inside_count

print("\n--- GEOMETRY VALIDATION RESULTS ---")
print("Points inside turbine:", inside_count)
print("Points outside turbine:", outside_count)
print("Total points:", len(points))

if inside_count == 0:
    print("\nPASS: No sampled points are inside the turbine mesh.")
else:
    print("\nWARNING: Some points are inside the turbine mesh.")

print("\nValidation completed.")
