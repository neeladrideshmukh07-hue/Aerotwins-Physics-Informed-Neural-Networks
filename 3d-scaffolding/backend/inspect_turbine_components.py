
import trimesh
from pathlib import Path

STL_PATH = Path(
    r"C:\Users\Public\aerotwin_turbine_geometry.stl"
)

mesh = trimesh.load_mesh(STL_PATH, process=True)
components = mesh.split(only_watertight=False)

print("=" * 65)
print("AEROTWIN COMPONENT GEOMETRY DETAILS")
print("=" * 65)

for index, component in enumerate(components, start=1):
    print(f"\nCOMPONENT {index}")
    print("Vertices:", len(component.vertices))
    print("Faces:", len(component.faces))
    print("Dimensions:", component.extents.round(5))
    print("Bounds:", component.bounds.round(5))
    print("Surface area:", round(component.area, 6))
    print("Volume:", round(component.volume, 8))
    print("Watertight:", component.is_watertight)
    print("Winding:", component.is_winding_consistent)
    print("Degenerate faces:", len(component.nondegenerate_faces()))

print("\nInspection completed.")
print("=" * 65)
