
"""
AeroTwin - Collocation Point Quality Analysis
Correlation, density and uniformity assessment.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "generated" / "collocation_points.csv"
OUTPUT_DIR = BASE_DIR / "generated"

OUTPUT_DIR.mkdir(exist_ok=True)


def analyze_quality():

    data = pd.read_csv(DATA_PATH)
    coordinates = data[["x", "y", "z"]]

    if data.empty or not np.isfinite(coordinates.to_numpy()).all():
        raise ValueError("Dataset is empty or contains invalid values.")

    print("=" * 55)
    print("AEROTWIN - COLLOCATION POINT QUALITY ANALYSIS")
    print("=" * 55)

    # 1. Correlation analysis
    correlation = coordinates.corr()

    print("\n1. COORDINATE CORRELATION")
    print(correlation.round(4))

    correlation.to_csv(
        OUTPUT_DIR / "coordinate_correlation.csv"
    )

    # 2. Coordinate density analysis
    print("\n2. POINT DENSITY ANALYSIS")

    density_results = []

    fig, axes = plt.subplots(1, 3, figsize=(15, 5))

    for ax, column in zip(axes, ["x", "y", "z"]):

        counts, edges = np.histogram(
            coordinates[column],
            bins=20,
            range=(0, 1)
        )

        density_results.append({
            "Coordinate": column,
            "Minimum Bin Count": int(counts.min()),
            "Maximum Bin Count": int(counts.max()),
            "Mean Bin Count": float(counts.mean()),
            "Bin Count CV": float(
                counts.std() / counts.mean()
            )
        })

        ax.hist(
            coordinates[column],
            bins=20,
            range=(0, 1),
            edgecolor="black"
        )

        ax.set_title(f"{column.upper()} Density")
        ax.set_xlabel("Coordinate")
        ax.set_ylabel("Number of Points")
        ax.grid(axis="y", alpha=0.3)

    plt.suptitle("AeroTwin - Coordinate Density Analysis")
    plt.tight_layout()

    density_image = OUTPUT_DIR / "coordinate_density_analysis.png"
    plt.savefig(density_image, dpi=300)
    plt.close()

    density_df = pd.DataFrame(density_results)

    density_df.to_csv(
        OUTPUT_DIR / "coordinate_density.csv",
        index=False
    )

    print(density_df.round(4).to_string(index=False))

    # 3. Uniformity assessment
    print("\n3. UNIFORMITY ASSESSMENT")

    uniformity_results = []

    for column in ["x", "y", "z"]:

        values = coordinates[column]

        uniformity_results.append({
            "Coordinate": column,
            "Mean": values.mean(),
            "Expected Mean": 0.5,
            "Standard Deviation": values.std(),
            "Expected Std (theoretical)": np.sqrt(1 / 12),
            "Within Domain": bool(
                values.between(0, 1).all()
            )
        })

    uniformity_df = pd.DataFrame(uniformity_results)

    print(uniformity_df.round(5).to_string(index=False))

    uniformity_df.to_csv(
        OUTPUT_DIR / "uniformity_assessment.csv",
        index=False
    )

    # 4. Overall quality report
    report = [
        "AEROTWIN - COLLOCATION POINT QUALITY REPORT",
        "=" * 50,
        f"Total points: {len(data)}",
        f"Dataset shape: {data.shape}",
        f"Missing values: {data.isnull().sum().sum()}",
        f"Duplicate points: {data.duplicated().sum()}",
        f"All values finite: {np.isfinite(coordinates.to_numpy()).all()}",
        f"All coordinates in [0,1]: {coordinates.ge(0).all().all() and coordinates.le(1).all().all()}",
        "",
        "Coordinate correlation:",
        correlation.to_string(),
        "",
        "Density analysis:",
        density_df.to_string(index=False),
        "",
        "Uniformity assessment:",
        uniformity_df.to_string(index=False),
        "",
        "Note: These are statistical diagnostics, not proof",
        "that points satisfy turbine geometry or physics constraints."
    ]

    report_path = OUTPUT_DIR / "collocation_quality_report.txt"

    report_path.write_text(
        "\n".join(report),
        encoding="utf-8"
    )

    print("\nQUALITY REPORT SAVED")
    print(report_path)

    print("\nAll analysis files generated successfully!")


if __name__ == "__main__":
    analyze_quality()
