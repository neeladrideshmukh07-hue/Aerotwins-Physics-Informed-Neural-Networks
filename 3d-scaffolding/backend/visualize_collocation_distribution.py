
"""
AeroTwin - Collocation Point Distribution Analysis
Visualize X, Y and Z coordinate distributions.
"""

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

CSV_PATH = BASE_DIR / "generated" / "collocation_points.csv"
OUTPUT_DIR = BASE_DIR / "generated"

OUTPUT_DIR.mkdir(exist_ok=True)


def visualize_distribution():

    # Load collocation dataset
    data = pd.read_csv(CSV_PATH)

    print("=" * 50)
    print("AEROTWIN - COORDINATE DISTRIBUTION ANALYSIS")
    print("=" * 50)

    # Create three coordinate histograms
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))

    coordinates = ["x", "y", "z"]

    for ax, coordinate in zip(axes, coordinates):

        ax.hist(
            data[coordinate],
            bins=30,
            edgecolor="black",
            alpha=0.8
        )

        ax.set_title(
            f"{coordinate.upper()} Coordinate Distribution"
        )

        ax.set_xlabel("Coordinate Value")
        ax.set_ylabel("Number of Points")

        ax.grid(axis="y", alpha=0.3)

        print(
            f"{coordinate.upper()} - "
            f"Mean: {data[coordinate].mean():.4f}, "
            f"Std: {data[coordinate].std():.4f}"
        )

    fig.suptitle(
        "AeroTwin - 3D Collocation Point Distribution",
        fontsize=15
    )

    plt.tight_layout()

    output_path = (
        OUTPUT_DIR / "collocation_distribution.png"
    )

    plt.savefig(output_path, dpi=300)

    print("\nDistribution visualization saved!")
    print("Location:", output_path)

    plt.show()


if __name__ == "__main__":
    visualize_distribution()
