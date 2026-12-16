
import os
import json
import numpy as np
import trimesh
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

# =================================================
# AEROTWIN - PROFESSIONAL COMPUTATIONAL DOMAIN VIEW
# External airflow around axial-flow turbine
# =================================================

STL_PATH = r"C:\Users\Public\aerotwin_turbine_geometry_repaired.stl"
CONFIG_PATH = r"generated\computational_domain.json"
OUTPUT_PATH = r"generated\professional_computational_domain.png"

print("\n===== AEROTWIN DOMAIN VISUALIZATION =====")

# Load configuration and geometry
with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    config = json.load(f)

domain = config["domain"]
mesh = trimesh.load_mesh(STL_PATH, process=True)

if not mesh.is_watertight:
    raise ValueError("Turbine mesh failed watertight validation.")

components = mesh.split(only_watertight=False)

# =================================================
# FIGURE SETUP
# =================================================

fig = plt.figure(figsize=(15, 11))
ax = fig.add_subplot(111, projection="3d")

# =================================================
# COMPUTATIONAL DOMAIN BOUNDARIES
# =================================================

xmin = domain["x_min"]
xmax = domain["x_max"]
yin = domain["y_inlet"]
yout = domain["y_outlet"]
zmin = domain["z_min"]
zmax = domain["z_max"]

# Create rectangular faces
faces = [
    # Inlet plane (Y minimum)
    [[xmin, yin, zmin], [xmax, yin, zmin],
     [xmax, yin, zmax], [xmin, yin, zmax]],

    # Outlet plane (Y maximum)
    [[xmin, yout, zmin], [xmax, yout, zmin],
     [xmax, yout, zmax], [xmin, yout, zmax]],

    # X minimum
    [[xmin, yin, zmin], [xmin, yout, zmin],
     [xmin, yout, zmax], [xmin, yin, zmax]],

    # X maximum
    [[xmax, yin, zmin], [xmax, yout, zmin],
     [xmax, yout, zmax], [xmax, yin, zmax]],

    # Z minimum
    [[xmin, yin, zmin], [xmax, yin, zmin],
     [xmax, yout, zmin], [xmin, yout, zmin]],

    # Z maximum
    [[xmin, yin, zmax], [xmax, yin, zmax],
     [xmax, yout, zmax], [xmin, yout, zmax]]
]

# Transparent domain surfaces
domain_surface = Poly3DCollection(
    faces,
    alpha=0.035,
    facecolor="steelblue",
    edgecolor="gray",
    linewidth=0.8
)

ax.add_collection3d(domain_surface)

# Highlight inlet and outlet planes
for face, color in [(faces[0], "green"), (faces[1], "red")]:
    plane = Poly3DCollection(
        [face],
        alpha=0.16,
        facecolor=color,
        edgecolor=color,
        linewidth=1.5
    )
    ax.add_collection3d(plane)

# =================================================
# TURBINE GEOMETRY
# =================================================

for component in components:

    vertices = component.vertices
    triangles = component.faces

    surface = Poly3DCollection(
        vertices[triangles],
        alpha=0.85,
        facecolor="dimgray",
        edgecolor="none"
    )

    ax.add_collection3d(surface)

# =================================================
# AIRFLOW DIRECTION
# =================================================

# Inlet at -Y, outlet at +Y.
# Flow direction is positive Y.

ax.quiver(
    0, yin + 4, 0,
    0, 18, 0,
    color="blue",
    linewidth=3,
    arrow_length_ratio=0.12
)

ax.text(
    0, yin + 24, 0,
    "AIRFLOW (+Y)",
    color="blue",
    fontsize=11,
    ha="center"
)

# =================================================
# LABELS
# =================================================

ax.text(
    0, yin, zmax,
    "INLET",
    color="green",
    fontsize=12,
    ha="center"
)

ax.text(
    0, yout, zmax,
    "OUTLET",
    color="red",
    fontsize=12,
    ha="center"
)

ax.text(0, 0, 0, "ROTOR", color="black", fontsize=10)

# =================================================
# AXES AND DISPLAY
# =================================================

ax.set_xlim(xmin, xmax)
ax.set_ylim(yin, yout)
ax.set_zlim(zmin, zmax)

ax.set_xlabel("X - Lateral Direction", labelpad=12)
ax.set_ylabel("Y - Rotor / Flow Axis", labelpad=12)
ax.set_zlabel("Z - Vertical Direction", labelpad=12)

ax.set_title(
    "AEROTWIN | External Airflow Computational Domain",
    fontsize=16,
    fontweight="bold",
    pad=22
)

ax.set_box_aspect((
    xmax - xmin,
    yout - yin,
    zmax - zmin
))

ax.view_init(elev=23, azim=-55)

# Legend proxies
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

legend_items = [
    Patch(facecolor="dimgray", label="Turbine Geometry"),
    Patch(facecolor="green", alpha=0.3, label="Inlet Boundary"),
    Patch(facecolor="red", alpha=0.3, label="Outlet Boundary"),
    Patch(facecolor="steelblue", alpha=0.15, label="Computational Domain"),
    Line2D([0], [0], color="blue", linewidth=2, label="Airflow Direction (+Y)")
]

ax.legend(
    handles=legend_items,
    loc="upper left",
    fontsize=9
)

# =================================================
# SAVE OUTPUT
# =================================================

os.makedirs("generated", exist_ok=True)

plt.savefig(
    OUTPUT_PATH,
    dpi=300,
    bbox_inches="tight",
    facecolor="white"
)

print("Turbine components:", len(components))
print("Domain dimensions:",
      domain["length_x"],
      domain["length_y"],
      domain["length_z"])

print("Inlet coordinate:", yin)
print("Outlet coordinate:", yout)
print("Airflow direction: +Y")
print("Visualization saved:", OUTPUT_PATH)

plt.show()

print("\nVisualization completed.")
