
import trimesh
from pathlib import Path

INPUT_FILE = Path(
    r"C:\Users\Public\aerotwin_turbine_geometry.stl"
)

OUTPUT_FILE = Path(
    r"C:\Users\Public\aerotwin_turbine_geometry_repaired.stl"
)

print("=" * 60)
print("AEROTWIN TURBINE GEOMETRY REPAIR")
print("=" * 60)

# Load original STL
mesh = trimesh.load_mesh(INPUT_FILE, process=True)

# Separate connected components
components = mesh.split(only_watertight=False)

print("Original components:", len(components))

repaired_components = []

for index, component in enumerate(components, start=1):

    print(f"\nComponent {index}")
    print("Vertices:", len(component.vertices))
    print("Faces:", len(component.faces))

    # Remove degenerate and duplicate faces
    component.update_faces(component.nondegenerate_faces())
    component.update_faces(component.unique_faces())

    # Remove unreferenced vertices
    component.remove_unreferenced_vertices()

    # Skip components with insufficient geometry
    if len(component.faces) < 4:
        print("Skipped: insufficient geometry")
        continue

    # Correct face winding
    trimesh.repair.fix_normals(
        component,
        multibody=True
    )

    print("Watertight:", component.is_watertight)
    print("Winding:", component.is_winding_consistent)
    print("Volume:", round(component.volume, 6))

    repaired_components.append(component)

# Combine repaired components
repaired_mesh = trimesh.util.concatenate(
    repaired_components
)

# Final normal correction
trimesh.repair.fix_normals(
    repaired_mesh,
    multibody=True
)

# Export repaired mesh
repaired_mesh.export(OUTPUT_FILE)

print("\n" + "=" * 60)
print("REPAIR SUMMARY")
print("=" * 60)

print("Remaining components:", len(repaired_components))
print("Vertices:", len(repaired_mesh.vertices))
print("Faces:", len(repaired_mesh.faces))
print("Watertight:", repaired_mesh.is_watertight)
print("Winding consistent:", repaired_mesh.is_winding_consistent)
print("Volume:", repaired_mesh.volume)

print("\nSaved:", OUTPUT_FILE)
print("Repair process completed.")
