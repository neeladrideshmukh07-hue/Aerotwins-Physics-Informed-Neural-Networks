
import os
import json
import numpy as np
import pandas as pd
import trimesh
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

# =====================================================
# AEROTWIN - STRUCTURED COLLOCATION VISUALIZATION
# =====================================================

STL_PATH = r"C:\Users\Public\aerotwin_turbine_geometry_repaired.stl"
DOMAIN_PATH = r"generated\computational_domain.json"
DATA_PATH = r"generated\structured_collocation_points.csv"

OUTPUT_DIR = "generated"

print("\n===== AEROTWIN STRUCTURED VISUALIZATION =====")

# -----------------------------------------------------
# LOAD INPUTS
# -----------------------------------------------------

for path in [STL_PATH, DOMAIN_PATH, DATA_PATH]:
    if not os.path.exists(path):
        raise FileNotFoundError(path)

mesh = trimesh.load_mesh(STL_PATH, process=True)

with open(DOMAIN_PATH, "r", encoding="utf-8") as file:
    config = json.load(file)

domain = config["domain"]

data = pd.read_csv(DATA_PATH)

required = {"x", "y", "z", "region"}

if not required.issubset(data.columns):
    raise ValueError("Structured dataset columns are incomplete.")

print("Turbine loaded:", len(mesh.faces), "faces")
print("Total points:", len(data))

# -----------------------------------------------------
# SPLIT DATASETS
# -----------------------------------------------------

global_points = data[data["region"] == "global"][
    ["x", "y", "z"]
].to_numpy()

near_points = data[data["region"] == "near_blade"][
    ["x", "y", "z"]
].to_numpy()

wake_points = data[data["region"] == "wake"][
    ["x", "y", "z"]
].to_numpy()

print("Global:", len(global_points))
print("Near-blade:", len(near_points))
print("Wake:", len(wake_points))

# -----------------------------------------------------
# DISPLAY SAMPLING
# -----------------------------------------------------

rng = np.random.default_rng(42)

def display_sample(points, maximum):
    if len(points) <= maximum:
        return points

    indices = rng.choice(
        len(points),
        size=maximum,
        replace=False
    )

    return points[indices]

# Full-domain display uses subsets to improve rendering speed.
global_display = display_sample(global_points, 5000)
near_display = display_sample(near_points, 5000)
wake_display = display_sample(wake_points, 5000)

# -----------------------------------------------------
# TURBINE SURFACE HELPER
# -----------------------------------------------------

components = mesh.split(only_watertight=False)

def draw_turbine(ax, alpha=0.8):
    for component in components:
        ax.plot_trisurf(
            component.vertices[:, 0],
            component.vertices[:, 1],
            component.vertices[:, 2],
            triangles=component.faces,
            color="dimgray",
            alpha=alpha,
            linewidth=0
        )

# -----------------------------------------------------
# DOMAIN BOX HELPER
# -----------------------------------------------------

def draw_domain_box(ax):
    x0, x1 = domain["x_min"], domain["x_max"]
    y0, y1 = domain["y_inlet"], domain["y_outlet"]
    z0, z1 = domain["z_min"], domain["z_max"]

    corners = np.array([
        [x0, y0, z0], [x1, y0, z0],
        [x1, y1, z0], [x0, y1, z0],
        [x0, y0, z1], [x1, y0, z1],
        [x1, y1, z1], [x0, y1, z1]
    ])

    edges = [
        (0, 1), (1, 2), (2, 3), (3, 0),
        (4, 5), (5, 6), (6, 7), (7, 4),
        (0, 4), (1, 5), (2, 6), (3, 7)
    ]

    for a, b in edges:
        ax.plot(
            *zip(corners[a], corners[b]),
            color="gray",
            linewidth=0.8,
            alpha=0.6
        )

# -----------------------------------------------------
# FIGURE
# -----------------------------------------------------

fig = plt.figure(figsize=(19, 9))

# Full computational domain
ax1 = fig.add_subplot(121, projection="3d")

draw_domain_box(ax1)

# Turbine
draw_turbine(ax1)

# Sampling regions
ax1.scatter(
    global_display[:, 0],
    global_display[:, 1],
    global_display[:, 2],
    s=2,
    alpha=0.13,
    label="Global airflow"
)

ax1.scatter(
    wake_display[:, 0],
    wake_display[:, 1],
    wake_display[:, 2],
    s=2,
    alpha=0.18,
    label="Wake region"
)

ax1.scatter(
    near_display[:, 0],
    near_display[:, 1],
    near_display[:, 2],
    s=3,
    alpha=0.4,
    label="Near-blade region"
)

ax1.set_xlim(domain["x_min"], domain["x_max"])
ax1.set_ylim(domain["y_inlet"], domain["y_outlet"])
ax1.set_zlim(domain["z_min"], domain["z_max"])

ax1.set_box_aspect((
    domain["length_x"],
    domain["length_y"],
    domain["length_z"]
))

ax1.set_title("Full Computational Domain")
ax1.set_xlabel("X")
ax1.set_ylabel("Y - Flow Axis")
ax1.set_zlabel("Z")
ax1.view_init(elev=22, azim=-55)

# -----------------------------------------------------
# ROTOR AND WAKE CLOSE-UP
# -----------------------------------------------------

ax2 = fig.add_subplot(122, projection="3d")

draw_turbine(ax2)

# Display near-blade and wake samples
near_close = display_sample(near_points, 5000)
wake_close = display_sample(wake_points, 5000)

ax2.scatter(
    near_close[:, 0],
    near_close[:, 1],
    near_close[:, 2],
    s=4,
    alpha=0.5,
    label="Near-blade"
)

ax2.scatter(
    wake_close[:, 0],
    wake_close[:, 1],
    wake_close[:, 2],
    s=2,
    alpha=0.15,
    label="Wake"
)

ax2.set_xlim(-1.7 * 5.5, 1.7 * 5.5)
ax2.set_ylim(-1.5 * 5.5, 10 * 5.5)
ax2.set_zlim(-1.7 * 5.5, 1.7 * 5.5)

ax2.set_box_aspect((18.7, 63.25, 18.7))

ax2.set_title("Rotor and Downstream Sampling")
ax2.set_xlabel("X")
ax2.set_ylabel("Y - Flow Axis")
ax2.set_zlabel("Z")
ax2.view_init(elev=22, azim=-55)

# -----------------------------------------------------
# MAIN TITLE AND LEGEND
# -----------------------------------------------------

fig.suptitle(
    "AEROTWIN | STRUCTURED COLLOCATION POINT DISTRIBUTION",
    fontsize=17,
    fontweight="bold"
)

legend_items = [
    Patch(facecolor="dimgray", label="Turbine Geometry"),
    Patch(facecolor="C0", label="Global Airflow Points"),
    Patch(facecolor="C1", label="Wake Points"),
    Patch(facecolor="C2", label="Near-Blade Points")
]

fig.legend(
    handles=legend_items,
    loc="lower center",
    ncol=4,
    fontsize=10
)

fig.tight_layout(rect=[0, 0.08, 1, 0.93])

# -----------------------------------------------------
# SAVE
# -----------------------------------------------------

os.makedirs(OUTPUT_DIR, exist_ok=True)

output_path = os.path.join(
    OUTPUT_DIR,
    "professional_structured_collocation_visualization.png"
)

plt.savefig(
    output_path,
    dpi=300,
    bbox_inches="tight"
)

print("\nVisualization saved:", output_path)
print("Displayed points are subsets for rendering only.")
print("Original datasets remain unchanged.")

plt.show()

print("\nVisualization completed.")
