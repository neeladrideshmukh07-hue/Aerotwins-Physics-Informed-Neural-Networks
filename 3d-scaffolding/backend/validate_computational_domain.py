
import os
import json
import numpy as np
import pandas as pd
import trimesh

# ==========================================
# AEROTWIN - CORRECTED DOMAIN VALIDATION
# ==========================================

CONFIG_PATH = r"generated\computational_domain.json"
CSV_PATH = r"generated\domain_boundary_points.csv"
STL_PATH = r"C:\Users\Public\aerotwin_turbine_geometry_repaired.stl"

REPORT_PATH = r"generated\domain_validation_report.txt"

print("\n===== AEROTWIN DOMAIN VALIDATION =====")

for path in [CONFIG_PATH, CSV_PATH, STL_PATH]:
    if not os.path.exists(path):
        raise FileNotFoundError(path)

with open(CONFIG_PATH, "r", encoding="utf-8") as file:
    config = json.load(file)

domain = config["domain"]

data = pd.read_csv(CSV_PATH)
mesh = trimesh.load_mesh(STL_PATH, process=True)

results = []

def check(name, passed, details):
    status = "PASS" if passed else "FAIL"
    message = f"{status}: {name} - {details}"
    print(message)
    results.append((name, bool(passed), details))

print("\n--- DATASET CHECKS ---")

required_columns = {"x", "y", "z", "boundary"}

check(
    "Required CSV columns",
    required_columns.issubset(data.columns),
    str(list(data.columns))
)

points = data[["x", "y", "z"]].to_numpy(dtype=float)

check(
    "Dataset shape",
    points.ndim == 2 and points.shape[1] == 3,
    str(points.shape)
)

check(
    "Finite coordinates",
    bool(np.isfinite(points).all()),
    "All coordinates are finite"
)

print("\n--- DOMAIN CHECKS ---")

check(
    "Turbine watertight",
    mesh.is_watertight,
    str(mesh.is_watertight)
)

bounds = mesh.bounds

fits = (
    bounds[0, 0] >= domain["x_min"]
    and bounds[1, 0] <= domain["x_max"]
    and bounds[0, 1] >= domain["y_inlet"]
    and bounds[1, 1] <= domain["y_outlet"]
    and bounds[0, 2] >= domain["z_min"]
    and bounds[1, 2] <= domain["z_max"]
)

check("Turbine fits inside domain", fits, str(fits))

inside = (
    (points[:, 0] >= domain["x_min"])
    & (points[:, 0] <= domain["x_max"])
    & (points[:, 1] >= domain["y_inlet"])
    & (points[:, 1] <= domain["y_outlet"])
    & (points[:, 2] >= domain["z_min"])
    & (points[:, 2] <= domain["z_max"])
)

check(
    "All boundary coordinates inside domain",
    bool(inside.all()),
    f"{inside.sum()}/{len(points)}"
)

print("\n--- INDIVIDUAL BOUNDARY VALIDATION ---")

expected_counts = {
    "inlet": 3136,
    "outlet": 3136,
    "x_min": 6216,
    "x_max": 6216,
    "z_min": 6216,
    "z_max": 6216
}

tolerance = 1e-8

plane_checks = {
    "inlet": lambda p: np.isclose(
        p[:, 1], domain["y_inlet"], atol=tolerance
    ),
    "outlet": lambda p: np.isclose(
        p[:, 1], domain["y_outlet"], atol=tolerance
    ),
    "x_min": lambda p: np.isclose(
        p[:, 0], domain["x_min"], atol=tolerance
    ),
    "x_max": lambda p: np.isclose(
        p[:, 0], domain["x_max"], atol=tolerance
    ),
    "z_min": lambda p: np.isclose(
        p[:, 2], domain["z_min"], atol=tolerance
    ),
    "z_max": lambda p: np.isclose(
        p[:, 2], domain["z_max"], atol=tolerance
    )
}

for name, expected in expected_counts.items():

    surface = data[data["boundary"] == name]
    surface_points = surface[["x", "y", "z"]].to_numpy(dtype=float)

    count_valid = len(surface_points) == expected

    plane_valid = (
        len(surface_points) > 0
        and bool(plane_checks[name](surface_points).all())
    )

    passed = count_valid and plane_valid

    check(
        f"{name} boundary",
        passed,
        f"Count={len(surface_points)}, Expected={expected}, "
        f"Correct plane={plane_valid}"
    )

# Verify boundary labels
actual_labels = set(data["boundary"].unique())
expected_labels = set(expected_counts.keys())

check(
    "Boundary labels",
    actual_labels == expected_labels,
    str(sorted(actual_labels))
)

print("\n--- DUPLICATE ANALYSIS ---")

unique_points = len(np.unique(points, axis=0))
duplicates = len(points) - unique_points

print("Total surface records:", len(points))
print("Unique coordinates:", unique_points)
print("Shared edge/corner records:", duplicates)
print("Note: Shared boundary coordinates are expected.")

# ==========================================
# FINAL REPORT
# ==========================================

overall = all(passed for _, passed, _ in results)

os.makedirs("generated", exist_ok=True)

with open(REPORT_PATH, "w", encoding="utf-8") as file:
    file.write("AEROTWIN DOMAIN VALIDATION REPORT\n")
    file.write("=" * 45 + "\n")

    for name, passed, details in results:
        status = "PASS" if passed else "FAIL"
        file.write(f"{status}: {name} - {details}\n")

    file.write(f"\nTotal records: {len(points)}\n")
    file.write(f"Unique coordinates: {unique_points}\n")
    file.write(f"Shared edge/corner records: {duplicates}\n")
    file.write(f"\nOVERALL RESULT: {'PASS' if overall else 'FAIL'}\n")

print("\n==========================================")
print("OVERALL RESULT:", "PASS" if overall else "FAIL")
print("Report saved:", REPORT_PATH)
print("==========================================")
