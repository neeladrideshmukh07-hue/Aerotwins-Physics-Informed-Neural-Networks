
import os
import numpy as np
import trimesh
import matplotlib.pyplot as plt

# File paths
STL_PATH = r"C:\Users\Public\aerotwin_turbine_geometry_repaired.stl"
POINTS_PATH = r"generated\airflow_collocation_points.npy"
OUTPUT_PATH = r"generated\turbine_airflow_visualization.png"

print("\n===== AEROTWIN 3D VISUALIZATION =====")

# Check files
if not os.path.exists(STL_PATH):
    raise FileNotFoundError(STL_PATH)

if not os.path.exists(POINTS_PATH):
    raise FileNotFoundError(POINTS_PATH)

# Load turbine and airflow points
mesh = trimesh.load_mesh(STL_PATH, process=True)
points = np.load(POINTS_PATH)

print("Turbine loaded:", len(mesh.faces), "faces")
print("Airflow points:", len(points))

# Create figure
fig = plt.figure(figsize=(12, 9))
ax = fig.add_subplot(111, projection="3d")

# Plot turbine components
components = mesh.split(only_watertight=False)

for component in components:
    faces = component.faces

    ax.plot_trisurf(
        component.vertices[:, 0],
        component.vertices[:, 1],
        component.vertices[:, 2],
        triangles=faces,
        alpha=0.65,
        linewidth=0.1
    )

# Plot airflow points
ax.scatter(
    points[:, 0],
    points[:, 1],
    points[:, 2],
    s=1,
    alpha=0.12,
    label="Airflow Collocation Points"
)

# Domain boundaries
ax.set_xlim(-4, 4)
ax.set_ylim(-2, 2)
ax.set_zlim(-4, 4)

ax.set_xlabel("X")
ax.set_ylabel("Y")
ax.set_zlabel("Z")

ax.set_title("AeroTwin Turbine with Airflow Collocation Points")
ax.legend()

# Equal visual scaling
ax.set_box_aspect((8, 4, 8))

# Save visualization
os.makedirs("generated", exist_ok=True)
plt.savefig(OUTPUT_PATH, dpi=250, bbox_inches="tight")

print("\nVisualization saved:", OUTPUT_PATH)

plt.show()

print("\nVisualization completed.")
