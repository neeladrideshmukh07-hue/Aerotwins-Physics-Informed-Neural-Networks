
import os
import trimesh

# Repaired turbine STL
stl_path = r"C:\Users\Public\aerotwin_turbine_geometry_repaired.stl"

print("\n========== TURBINE GEOMETRY VALIDATION ==========")

# 1. Check STL file
if not os.path.exists(stl_path):
    print("ERROR: Turbine STL file not found!")
    print("Expected:", stl_path)
    raise SystemExit(1)

# 2. Load turbine geometry
mesh = trimesh.load_mesh(stl_path, process=True)

# 3. Basic information
print("\n--- TURBINE MODEL INFORMATION ---")
print("File:", stl_path)
print("Vertices:", len(mesh.vertices))
print("Faces:", len(mesh.faces))
print("Dimensions (X, Y, Z):", mesh.extents)
print("Surface Area:", mesh.area)
print("Volume:", mesh.volume)

# 4. Geometry quality
print("\n--- GEOMETRY QUALITY ---")
print("Watertight:", mesh.is_watertight)
print("Winding Consistent:", mesh.is_winding_consistent)
print("Euler Number:", mesh.euler_number)

# 5. Connected components
components = mesh.split(only_watertight=False)

print("\n--- TURBINE COMPONENT ANALYSIS ---")
print("Total Components:", len(components))

for index, component in enumerate(components, start=1):
    print(f"\nComponent {index}")
    print("Vertices:", len(component.vertices))
    print("Faces:", len(component.faces))
    print("Dimensions:", component.extents)
    print("Watertight:", component.is_watertight)
    print("Winding Consistent:", component.is_winding_consistent)
    print("Volume:", component.volume)

# 6. Final validation
print("\n--- FINAL VALIDATION ---")

if mesh.is_watertight and mesh.is_winding_consistent:
    print("PASS: All mesh edges are closed.")
    print("PASS: Face winding is consistent.")
else:
    print("WARNING: Geometry needs further inspection.")

if len(components) == 9:
    print("PASS: Expected 9 major components detected.")
else:
    print("NOTE: Component count differs from the expected 9.")

print("\nTurbine geometry validation completed.")
