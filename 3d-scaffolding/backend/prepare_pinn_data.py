
"""
AeroTwin - Week 2
Prepare Collocation Points for PINN Integration
"""

import numpy as np
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent

CSV_PATH = BASE_DIR / "generated" / "collocation_points.csv"
OUTPUT_PATH = BASE_DIR / "generated" / "pinn_collocation_points.npy"


def prepare_pinn_data():

    # Load generated collocation points
    data = pd.read_csv(CSV_PATH)

    # Extract spatial coordinates
    coordinates = data[["x", "y", "z"]].to_numpy(
        dtype=np.float32
    )

    # Validate shape
    assert coordinates.shape == (10000, 3), (
        f"Unexpected dataset shape: {coordinates.shape}"
    )

    # Validate coordinate boundaries
    assert np.isfinite(coordinates).all()
    assert np.all(coordinates >= 0)
    assert np.all(coordinates <= 1)

    # Save NumPy array
    np.save(OUTPUT_PATH, coordinates)

    print("=" * 45)
    print("AEROTWIN - PINN DATA PREPARATION")
    print("=" * 45)

    print("Dataset shape:", coordinates.shape)
    print("Data type:", coordinates.dtype)
    print("All values finite:", np.isfinite(coordinates).all())

    print("\nFirst five coordinate points:")
    print(coordinates[:5])

    print("\nSaved successfully:")
    print(OUTPUT_PATH)

    return coordinates


if __name__ == "__main__":
    prepare_pinn_data()
