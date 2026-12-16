
import os
import numpy as np
import trimesh

# ==========================================
# AEROTWIN - TURBINE GEOMETRY VERIFICATION
# ==========================================

STL_PATH = r"C:\Users\Public\aerotwin_turbine_geometry_repaired.stl"
OUTPUT_DIR = "generated"
REPORT_PATH = os.path.join(
    OUTPUT_DIR,
    "turbine_geometry_verification.txt"
)

print("\n==========================================")
print(" AEROTWIN TURBINE GEOMETRY VERIFICATION")
print("==========================================")

if not os.path.exists(STL_PATH):
    raise FileNotFoundError(f"STL not found: {STL_PATH}")

mesh = trimesh.load_mesh(STL_PATH, process=True)

if not isinstance(mesh, trimesh.Trimesh):
    raise TypeError("Loaded STL is not a valid triangular mesh.")

components = mesh.split(only_watertight=False)

# Overall geometry
bounds = mesh.bounds
dimensions = mesh.extents
center = mesh.bounds.mean(axis=0)

axis_names = ["X", "Y", "Z"]

report = []

def add(text=""):
    print(text)
    report.append(str(text))

add("AEROTWIN GEOMETRY REPORT")
add("=" * 45)

add("\n1. FILE INFORMATION")
add(f"STL file: {STL_PATH}")
add(f"Vertices: {len(mesh.vertices)}")
add(f"Faces: {len(mesh.faces)}")

add("\n2. BOUNDING BOX")
for i, axis in enumerate(axis_names):
    add(
        f"{axis}: Minimum={bounds[0, i]:.6f}, "
        f"Maximum={bounds[1, i]:.6f}, "
        f"Extent={dimensions[i]:.6f}"
    )

add("\n3. GEOMETRIC CENTER")
for i, axis in enumerate(axis_names):
    add(f"{axis}: {center[i]:.6f}")

add("\n4. MESH QUALITY")
add(f"Watertight: {mesh.is_watertight}")
add(f"Winding consistent: {mesh.is_winding_consistent}")
add(f"Euler number: {mesh.euler_number}")
add(f"Surface area: {mesh.area:.6f}")
add(f"Volume: {mesh.volume:.6f}")

add("\n5. CONNECTED COMPONENT ANALYSIS")
add(f"Total components: {len(components)}")

for index, component in enumerate(components, start=1):
    comp_center = component.bounds.mean(axis=0)

    add(f"\nComponent {index}")
    add(f"  Vertices: {len(component.vertices)}")
    add(f"  Faces: {len(component.faces)}")
    add(f"  Dimensions: {component.extents}")
    add(f"  Center: {comp_center}")
    add(f"  Watertight: {component.is_watertight}")
    add(f"  Winding: {component.is_winding_consistent}")

# Preliminary rotor-axis observation
shortest_axis = int(np.argmin(dimensions))
longest_axis = int(np.argmax(dimensions))

add("\n6. PRELIMINARY ORIENTATION ANALYSIS")
add(f"Thinnest overall dimension: {axis_names[shortest_axis]}")
add(f"Longest overall dimension: {axis_names[longest_axis]}")
add(
    "Possible rotor axis: "
    f"{axis_names[shortest_axis]} (requires hub inspection)"
)

add("\n7. VALIDATION SUMMARY")

if mesh.is_watertight and mesh.is_winding_consistent:
    add("PASS: Overall mesh quality checks passed.")
else:
    add("WARNING: Mesh quality requires investigation.")

if len(components) == 9:
    add("PASS: Nine connected components detected.")
else:
    add("WARNING: Component count differs from expected nine.")

# Save report
os.makedirs(OUTPUT_DIR, exist_ok=True)

with open(REPORT_PATH, "w", encoding="utf-8") as file:
    file.write("\n".join(report))

add(f"\nReport saved: {REPORT_PATH}")
add("\nGeometry verification completed.")
