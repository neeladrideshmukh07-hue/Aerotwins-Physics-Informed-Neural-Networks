
import os
import trimesh

# Repaired turbine STL file
stl_path = r"C:\Users\Public\aerotwin_turbine_geometry_repaired.stl"

print("\n===== REPAIRED TURBINE GEOMETRY VALIDATION =====")

# Check whether the STL file exists
if not os.path.exists(stl_path):
    print("ERROR: Repaired STL file not found!")
    print("Expected location:", stl_path)
    raise SystemExit(1)

# Load STL geometry
mesh = trimesh.load_mesh(stl_path, process=True)

# Basic geometry information
print("\n--- BASIC INFORMATION ---")
print("File:", stl_path)
print("Vertices:", len(mesh.vertices))
print("Faces:", len(mesh.faces))
print("Dimensions:", mesh.extents)

# Mesh quality checks
print("\n--- MESH QUALITY ---")
print("Watertight:", mesh.is_watertight)
print("Winding consistent:", mesh.is_winding_consistent)
print("Euler number:", mesh.euler_number)
print("Volume:", mesh.volume)
print("Surface area:", mesh.area)

# Connected component analysis
components = mesh.split(only_watertight=False)

print("\n--- CONNECTED COMPONENTS ---")
print("Total components:", len(components))

for i, component in enumerate(components, start=1):
    print(f"\nComponent {i}")
    print("  Vertices:", len(component.vertices))
    print("  Faces:", len(component.faces))
    print("  Watertight:", component.is_watertight)
    print("  Winding consistent:", component.is_winding_consistent)
    print("  Volume:", component.volume)

# Final result
print("\n--- VALIDATION RESULT ---")

if mesh.is_watertight and mesh.is_winding_consistent:
    print("PASS: Mesh has no open boundaries and consistent face winding.")
else:
    print("CHECK REQUIRED: Mesh still has quality issues.")

print("\nValidation completed.")
