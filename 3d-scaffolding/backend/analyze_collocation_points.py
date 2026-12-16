
"""
AeroTwin - Collocation Point Statistical Analysis
Analyze generated 3D spatial coordinates.
"""

import numpy as np
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

CSV_PATH = BASE_DIR / "generated" / "collocation_points.csv"
OUTPUT_PATH = BASE_DIR / "generated" / "collocation_statistics.csv"


def analyze_points():

    # Load dataset
    data = pd.read_csv(CSV_PATH)

    coordinates = data[["x", "y", "z"]]

    # Calculate statistics
    statistics = pd.DataFrame({
        "Mean": coordinates.mean(),
        "Standard Deviation": coordinates.std(),
        "Minimum": coordinates.min(),
        "Maximum": coordinates.max(),
        "Median": coordinates.median(),
        "Variance": coordinates.var()
    })

    # Display results
    print("=" * 55)
    print("AEROTWIN - COLLOCATION POINT STATISTICS")
    print("=" * 55)

    print("\nTotal Points:", len(data))

    print("\nCoordinate Statistics:")
    print(statistics.round(6))

    print("\nOverall Dataset Information:")
    print("Dataset Shape:", data.shape)
    print("Missing Values:", data.isnull().sum().sum())
    print("Duplicate Points:", data.duplicated().sum())

    # Save statistics
    statistics.to_csv(OUTPUT_PATH)

    print("\nStatistics saved successfully!")
    print("Output:", OUTPUT_PATH)

    return statistics


if __name__ == "__main__":
    analyze_points()
