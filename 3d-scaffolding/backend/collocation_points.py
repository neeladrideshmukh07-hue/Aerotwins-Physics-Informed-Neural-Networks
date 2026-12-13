
"""
AeroTwin - Week 2
3D Collocation Point Generator

Purpose:
Generate random spatial coordinates (X, Y, Z)
for Physics-Informed Neural Network training.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


# ----------------------------------------
# 1. CONFIGURATION
# ----------------------------------------

NUMBER_OF_POINTS = 10000
RANDOM_SEED = 42

# Initial normalized 3D computational domain.
# Replace these limits with CAD-based bounds
# when the actual turbine geometry is available.

X_MIN, X_MAX = 0.0, 1.0
Y_MIN, Y_MAX = 0.0, 1.0
Z_MIN, Z_MAX = 0.0, 1.0


# ----------------------------------------
# 2. OUTPUT DIRECTORY
# ----------------------------------------

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "generated"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ----------------------------------------
# 3. GENERATE RANDOM 3D COORDINATES
# ----------------------------------------

def generate_collocation_points(number_of_points):

    np.random.seed(RANDOM_SEED)

    x = np.random.uniform(
        X_MIN, X_MAX, number_of_points
    )

    y = np.random.uniform(
        Y_MIN, Y_MAX, number_of_points
    )

    z = np.random.uniform(
        Z_MIN, Z_MAX, number_of_points
    )

    points = pd.DataFrame({
        "x": x,
        "y": y,
        "z": z
    })

    return points


# ----------------------------------------
# 4. SAVE COORDINATES TO CSV
# ----------------------------------------

def save_points(points):

    csv_path = OUTPUT_DIR / "collocation_points.csv"

    points.to_csv(csv_path, index=False)

    print("\nCSV file saved successfully!")
    print(f"Location: {csv_path}")


# ----------------------------------------
# 5. 3D VISUALIZATION
# ----------------------------------------

def visualize_points(points):

    fig = plt.figure(figsize=(10, 8))

    ax = fig.add_subplot(111, projection="3d")

    scatter = ax.scatter(
        points["x"],
        points["y"],
        points["z"],
        c=points["z"],
        cmap="plasma",
        s=5,
        alpha=0.6
    )

    ax.set_title(
        "AeroTwin - 3D Collocation Points",
        fontsize=14
    )

    ax.set_xlabel("X Coordinate")
    ax.set_ylabel("Y Coordinate")
    ax.set_zlabel("Z Coordinate")

    fig.colorbar(
        scatter,
        ax=ax,
        label="Z Coordinate"
    )

    ax.set_box_aspect((1, 1, 1))

    plt.tight_layout()

    image_path = OUTPUT_DIR / "collocation_points_3d.png"

    plt.savefig(image_path, dpi=300)

    print(f"3D visualization saved: {image_path}")

    plt.show()


# ----------------------------------------
# 6. MAIN EXECUTION
# ----------------------------------------

if __name__ == "__main__":

    print("=" * 50)
    print("AEROTWIN - COLLOCATION POINT GENERATOR")
    print("=" * 50)

    collocation_points = generate_collocation_points(
        NUMBER_OF_POINTS
    )

    print("\nGenerated Points:")
    print(collocation_points.head())

    print("\nDataset Information:")
    print(f"Total points: {len(collocation_points)}")
    print(f"Total coordinates: {collocation_points.shape[1]}")

    print("\nCoordinate Statistics:")
    print(collocation_points.describe())

    save_points(collocation_points)

    visualize_points(collocation_points)

    print("\nCollocation Point Generation Completed!")
