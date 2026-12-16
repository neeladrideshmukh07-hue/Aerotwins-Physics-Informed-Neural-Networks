
import os
import json
import numpy as np
import trimesh

# ==============================================
# AEROTWIN - COMPUTATIONAL DOMAIN DEFINITION
# External airflow around axial-flow turbine
# ==============================================

STL_PATH = r"C:\Users\Public\aerotwin_turbine_geometry_repaired.stl"
OUTPUT_DIR = "generated"

# Reference turbine diameter
D = 5.5

# Domain parameters (multiples of rotor diameter)
UPSTREAM_DISTANCE = 5 * D
DOWNSTREAM_DISTANCE = 15 * D
LATERAL_DISTANCE = 5 * D

# Boundary sampling resolution
BOUNDARY_SPACING = 1.0

# ==============================================
# LOAD AND VERIFY TURBINE
# ==============================================

print("\n===== AEROTWIN COMPUTATIONAL DOMAIN =====")

if not os.path.exists(STL_PATH):
    raise FileNotFoundError(STL_PATH)

mesh = trimesh.load_mesh(STL_PATH, process=True)

if not mesh.is_watertight:
    raise ValueError("Turbine mesh is not watertight.")

center = mesh.bounds.mean(axis=0)

print("Turbine loaded successfully.")
print("Turbine dimensions:", mesh.extents)
print("Turbine center:", center)

# ==============================================
# DEFINE COMPUTATIONAL DOMAIN
# ==============================================

# Rotor axis is Y.
# Incoming airflow travels in the -Y direction.

domain = {
    "x_min": -LATERAL_DISTANCE,
    "x_max": LATERAL_DISTANCE,

    "y_inlet": center[1] - UPSTREAM_DISTANCE,
    "y_outlet": center[1] + DOWNSTREAM_DISTANCE,

    "z_min": -LATERAL_DISTANCE,
    "z_max": LATERAL_DISTANCE
}

domain["length_x"] = domain["x_max"] - domain["x_min"]
domain["length_y"] = domain["y_outlet"] - domain["y_inlet"]
domain["length_z"] = domain["z_max"] - domain["z_min"]

# ==============================================
# CHECK TURBINE FITS INSIDE DOMAIN
# ==============================================

bounds = mesh.bounds

fits_inside = (
    bounds[0, 0] > domain["x_min"]
    and bounds[1, 0] < domain["x_max"]
    and bounds[0, 1] > domain["y_inlet"]
    and bounds[1, 1] < domain["y_outlet"]
    and bounds[0, 2] > domain["z_min"]
    and bounds[1, 2] < domain["z_max"]
)

if not fits_inside:
    raise ValueError("Turbine geometry does not fit inside domain.")

# ==============================================
# GENERATE DOMAIN BOUNDARY POINTS
# ==============================================

def axis_values(start, end, spacing):
    count = int(np.ceil((end - start) / spacing)) + 1
    return np.linspace(start, end, count)

x_values = axis_values(
    domain["x_min"], domain["x_max"], BOUNDARY_SPACING
)

y_values = axis_values(
    domain["y_inlet"], domain["y_outlet"], BOUNDARY_SPACING
)

z_values = axis_values(
    domain["z_min"], domain["z_max"], BOUNDARY_SPACING
)

boundary_sets = {}

# Inlet and outlet
Y, Z = np.meshgrid(y_values * 0 + domain["y_inlet"], z_values)
boundary_sets["inlet"] = np.column_stack([
    np.full(Y.size, domain["x_min"]),
    Y.ravel(),
    Z.ravel()
])

Y, Z = np.meshgrid(y_values * 0 + domain["y_outlet"], z_values)
boundary_sets["outlet"] = np.column_stack([
    np.full(Y.size, domain["x_max"]),
    Y.ravel(),
    Z.ravel()
])

# Correct inlet/outlet planes normal to Y
boundary_sets["inlet"] = np.column_stack([
    np.tile(x_values, len(z_values)),
    np.full(len(x_values) * len(z_values), domain["y_inlet"]),
    np.repeat(z_values, len(x_values))
])

boundary_sets["outlet"] = np.column_stack([
    np.tile(x_values, len(z_values)),
    np.full(len(x_values) * len(z_values), domain["y_outlet"]),
    np.repeat(z_values, len(x_values))
])

# Four lateral boundaries
boundary_sets["x_min"] = np.column_stack([
    np.full(len(y_values) * len(z_values), domain["x_min"]),
    np.repeat(y_values, len(z_values)),
    np.tile(z_values, len(y_values))
])

boundary_sets["x_max"] = np.column_stack([
    np.full(len(y_values) * len(z_values), domain["x_max"]),
    np.repeat(y_values, len(z_values)),
    np.tile(z_values, len(y_values))
])

boundary_sets["z_min"] = np.column_stack([
    np.tile(x_values, len(y_values)),
    np.repeat(y_values, len(x_values)),
    np.full(len(x_values) * len(y_values), domain["z_min"])
])

boundary_sets["z_max"] = np.column_stack([
    np.tile(x_values, len(y_values)),
    np.repeat(y_values, len(x_values)),
    np.full(len(x_values) * len(y_values), domain["z_max"])
])

# ==============================================
# SAVE DOMAIN CONFIGURATION
# ==============================================

os.makedirs(OUTPUT_DIR, exist_ok=True)

config = {
    "project": "AeroTwin",
    "simulation": "External airflow",
    "turbine_axis": "Y",
    "inlet_direction": "-Y",
    "outlet_direction": "+Y",
    "reference_diameter": D,
    "domain": domain,
    "boundary_spacing": BOUNDARY_SPACING,
    "turbine_fits_inside_domain": bool(fits_inside)
}

config_path = os.path.join(
    OUTPUT_DIR, "computational_domain.json"
)

with open(config_path, "w", encoding="utf-8") as file:
    json.dump(config, file, indent=4)

# ==============================================
# SAVE BOUNDARY DATA
# ==============================================

all_points = []
all_labels = []

for name, points in boundary_sets.items():
    all_points.append(points)
    all_labels.extend([name] * len(points))

boundary_points = np.vstack(all_points)

boundary_data = np.column_stack([
    boundary_points,
    np.array(all_labels, dtype=str)
])

csv_path = os.path.join(
    OUTPUT_DIR, "domain_boundary_points.csv"
)

np.savetxt(
    csv_path,
    boundary_data,
    delimiter=",",
    fmt="%s",
    header="x,y,z,boundary",
    comments=""
)

np.save(
    os.path.join(OUTPUT_DIR, "domain_boundary_points.npy"),
    boundary_points
)

# ==============================================
# REPORT
# ==============================================

report_path = os.path.join(
    OUTPUT_DIR, "computational_domain_report.txt"
)

report = [
    "AEROTWIN COMPUTATIONAL DOMAIN REPORT",
    "=" * 45,
    f"Rotor diameter: {D}",
    "Rotor axis: Y",
    "Incoming airflow: -Y",
    "",
    "DOMAIN DIMENSIONS",
    f"X: {domain['x_min']} to {domain['x_max']}",
    f"Y: {domain['y_inlet']} to {domain['y_outlet']}",
    f"Z: {domain['z_min']} to {domain['z_max']}",
    "",
    f"Domain length X: {domain['length_x']}",
    f"Domain length Y: {domain['length_y']}",
    f"Domain length Z: {domain['length_z']}",
    "",
    f"Turbine fits inside domain: {fits_inside}",
    f"Total boundary points: {len(boundary_points)}",
    "",
    "BOUNDARY POINT COUNTS"
]

for name, points in boundary_sets.items():
    report.append(f"{name}: {len(points)}")

with open(report_path, "w", encoding="utf-8") as file:
    file.write("\n".join(report))

print("\n".join(report))
print("\nSaved:")
print(config_path)
print(csv_path)
print(report_path)

print("\nComputational domain definition completed.")
