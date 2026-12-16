
import os
import json
import numpy as np
import pandas as pd
import trimesh

# =====================================================
# AEROTWIN - OPTIMIZED STRUCTURED COLLOCATION SAMPLING
# External airflow around axial-flow turbine
# =====================================================

STL_PATH = r"C:\Users\Public\aerotwin_turbine_geometry_repaired.stl"
DOMAIN_PATH = r"generated\computational_domain.json"

OUTPUT_DIR = "generated"

SEED = 42

GLOBAL_COUNT = 20000
NEAR_BLADE_COUNT = 10000
WAKE_COUNT = 20000

BATCH_SIZE = 4000
CONTAINMENT_BATCH = 128
MAX_ATTEMPTS = 100

D = 5.5

rng = np.random.default_rng(SEED)

# =====================================================
# LOAD GEOMETRY AND DOMAIN
# =====================================================

print("\n===== AEROTWIN STRUCTURED SAMPLING =====")

for path in [STL_PATH, DOMAIN_PATH]:
    if not os.path.exists(path):
        raise FileNotFoundError(path)

mesh = trimesh.load_mesh(STL_PATH, process=True)

with open(DOMAIN_PATH, "r", encoding="utf-8") as file:
    config = json.load(file)

domain = config["domain"]

if not mesh.is_watertight:
    raise ValueError("Turbine mesh is not watertight.")

if not mesh.is_winding_consistent:
    raise ValueError("Turbine mesh winding is inconsistent.")

components = mesh.split(only_watertight=False)

if not all(c.is_watertight and c.is_winding_consistent
           for c in components):
    raise ValueError("A turbine component failed mesh validation.")

os.makedirs(OUTPUT_DIR, exist_ok=True)

print("Turbine loaded:", len(mesh.faces), "faces")
print("Components:", len(components))
print("Rotor axis: Y")
print("Airflow direction: +Y")

# =====================================================
# CHUNKED GEOMETRY CONTAINMENT
# =====================================================

def check_inside_chunked(points, batch_size=CONTAINMENT_BATCH):
    """Check points in small batches to control memory usage."""

    result = np.zeros(len(points), dtype=bool)

    for start in range(0, len(points), batch_size):
        end = min(start + batch_size, len(points))

        result[start:end] = mesh.contains(
            points[start:end]
        )

    return result


# =====================================================
# DOMAIN MEMBERSHIP
# =====================================================

def inside_domain(points):
    return (
        (points[:, 0] >= domain["x_min"])
        & (points[:, 0] <= domain["x_max"])
        & (points[:, 1] >= domain["y_inlet"])
        & (points[:, 1] <= domain["y_outlet"])
        & (points[:, 2] >= domain["z_min"])
        & (points[:, 2] <= domain["z_max"])
    )


# =====================================================
# GENERATE GLOBAL AND WAKE POINTS
# =====================================================

def generate_outside_points(
    target,
    lower,
    upper,
    region_name
):
    accepted = []
    count = 0

    for attempt in range(1, MAX_ATTEMPTS + 1):

        if count >= target:
            break

        candidates = rng.uniform(
            lower,
            upper,
            size=(BATCH_SIZE, 3)
        )

        candidates = candidates[inside_domain(candidates)]

        if len(candidates) == 0:
            continue

        inside = check_inside_chunked(candidates)
        valid = candidates[~inside]

        remaining = target - count
        selected = valid[:remaining]

        if len(selected):
            accepted.append(selected)
            count += len(selected)

        print(
            f"{region_name}: {count}/{target} "
            f"(attempt {attempt})"
        )

    if count < target:
        raise RuntimeError(
            f"{region_name}: generated {count}/{target} points."
        )

    return np.vstack(accepted)


# =====================================================
# 1. GLOBAL AIRFLOW POINTS
# =====================================================

print("\n--- GLOBAL AIRFLOW SAMPLING ---")

global_lower = np.array([
    domain["x_min"],
    domain["y_inlet"],
    domain["z_min"]
])

global_upper = np.array([
    domain["x_max"],
    domain["y_outlet"],
    domain["z_max"]
])

global_points = generate_outside_points(
    GLOBAL_COUNT,
    global_lower,
    global_upper,
    "Global"
)


# =====================================================
# 2. NEAR-BLADE POINTS
# =====================================================

print("\n--- NEAR-BLADE SAMPLING ---")

# Generate surface samples in manageable batches.
# Offset along outward face normals.

near_blade_points_list = []
near_count = 0

offset_distances = D * np.array([
    0.02,
    0.05,
    0.10,
    0.20
])

for attempt in range(1, MAX_ATTEMPTS + 1):

    if near_count >= NEAR_BLADE_COUNT:
        break

    remaining = NEAR_BLADE_COUNT - near_count

    surface_count = max(2000, remaining * 3)

    surface_points, face_ids = trimesh.sample.sample_surface(
        mesh,
        surface_count
    )

    normals = mesh.face_normals[face_ids]

    offsets = rng.choice(
        offset_distances,
        size=len(surface_points)
    )

    candidates = (
        surface_points
        + normals * offsets[:, None]
    )

    domain_mask = inside_domain(candidates)
    candidates = candidates[domain_mask]

    if len(candidates) == 0:
        continue

    # CRITICAL FIX:
    # Check only 128 points per geometry query.
    inside = check_inside_chunked(candidates)

    valid = candidates[~inside]

    remaining = NEAR_BLADE_COUNT - near_count
    selected = valid[:remaining]

    if len(selected):
        near_blade_points_list.append(selected)
        near_count += len(selected)

    print(
        f"Near-blade: {near_count}/{NEAR_BLADE_COUNT} "
        f"(attempt {attempt})"
    )

if near_count < NEAR_BLADE_COUNT:
    raise RuntimeError(
        "Insufficient near-blade points. "
        "Increase MAX_ATTEMPTS or inspect geometry normals."
    )

near_blade_points = np.vstack(near_blade_points_list)


# =====================================================
# 3. DOWNSTREAM WAKE POINTS
# =====================================================

print("\n--- WAKE REGION SAMPLING ---")

wake_lower = np.array([
    -1.5 * D,
    0.5 * D,
    -1.5 * D
])

wake_upper = np.array([
    1.5 * D,
    min(10 * D, domain["y_outlet"]),
    1.5 * D
])

wake_points = generate_outside_points(
    WAKE_COUNT,
    wake_lower,
    wake_upper,
    "Wake"
)


# =====================================================
# 4. FINAL VALIDATION
# =====================================================

print("\n--- FINAL DATASET VALIDATION ---")

datasets = {
    "global": global_points,
    "near_blade": near_blade_points,
    "wake": wake_points
}

summary = {}

for name, points in datasets.items():

    if not np.isfinite(points).all():
        raise ValueError(f"{name}: non-finite coordinates.")

    if not inside_domain(points).all():
        raise ValueError(f"{name}: points outside domain.")

    inside_count = int(check_inside_chunked(points).sum())

    unique_count = len(np.unique(points, axis=0))

    summary[name] = {
        "count": len(points),
        "inside_turbine": inside_count,
        "unique_points": unique_count
    }

    print(f"\n{name.upper()}")
    print("Points:", len(points))
    print("Inside turbine:", inside_count)
    print("Unique points:", unique_count)

    if inside_count != 0:
        raise ValueError(f"{name}: turbine intersection detected.")


# =====================================================
# 5. SAVE SEPARATE DATASETS
# =====================================================

for name, points in datasets.items():

    np.save(
        os.path.join(
            OUTPUT_DIR,
            f"{name}_collocation_points.npy"
        ),
        points
    )

    pd.DataFrame(
        points,
        columns=["x", "y", "z"]
    ).to_csv(
        os.path.join(
            OUTPUT_DIR,
            f"{name}_collocation_points.csv"
        ),
        index=False
    )


# =====================================================
# 6. SAVE COMBINED DATASET
# =====================================================

combined_points = np.vstack([
    global_points,
    near_blade_points,
    wake_points
])

region_labels = (
    ["global"] * len(global_points)
    + ["near_blade"] * len(near_blade_points)
    + ["wake"] * len(wake_points)
)

combined_data = pd.DataFrame(
    combined_points,
    columns=["x", "y", "z"]
)

combined_data["region"] = region_labels

combined_data.to_csv(
    os.path.join(
        OUTPUT_DIR,
        "structured_collocation_points.csv"
    ),
    index=False
)

np.save(
    os.path.join(
        OUTPUT_DIR,
        "structured_collocation_points.npy"
    ),
    combined_points
)


# =====================================================
# 7. SAVE REPORT
# =====================================================

total_points = len(combined_points)

report = {
    "project": "AeroTwin",
    "sampling_method": "Structured region-based sampling",
    "random_seed": SEED,
    "rotor_axis": "Y",
    "airflow_direction": "+Y",
    "reference_diameter": D,
    "datasets": summary,
    "total_points": total_points,
    "all_points_outside_turbine": True,
    "containment_batch_size": CONTAINMENT_BATCH
}

with open(
    os.path.join(
        OUTPUT_DIR,
        "structured_sampling_report.json"
    ),
    "w",
    encoding="utf-8"
) as file:
    json.dump(report, file, indent=4)

print("\n==========================================")
print("STRUCTURED SAMPLING COMPLETED")
print("==========================================")
print("Global:", len(global_points))
print("Near-blade:", len(near_blade_points))
print("Wake:", len(wake_points))
print("Total:", total_points)
print("Geometry exclusion: PASSED")
print("Output folder:", OUTPUT_DIR)
