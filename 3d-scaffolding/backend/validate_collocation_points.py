
import pandas as pd
import numpy as np
from pathlib import Path

# Load generated dataset
BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "generated" / "collocation_points.csv"

data = pd.read_csv(CSV_PATH)

print("=" * 45)
print("AEROTWIN - DATASET VALIDATION")
print("=" * 45)

# 1. Check total points
print("\n1. Total Collocation Points:", len(data))

# 2. Check required columns
print("\n2. Coordinate Columns:", list(data.columns))

# 3. Check missing values
print("\n3. Missing Values:")
print(data.isnull().sum())

# 4. Check coordinate ranges
print("\n4. Coordinate Ranges:")
for column in ["x", "y", "z"]:
    print(
        f"{column.upper()}: "
        f"Minimum = {data[column].min():.4f}, "
        f"Maximum = {data[column].max():.4f}"
    )

# 5. Check duplicate points
print("\n5. Duplicate Points:", data.duplicated().sum())

# 6. Check valid coordinate boundaries
valid = (
    data[["x", "y", "z"]].ge(0).all().all()
    and data[["x", "y", "z"]].le(1).all().all()
)

print("\n6. Coordinates Within Domain:", valid)

# 7. Final validation
passed = (
    len(data) == 10000
    and list(data.columns) == ["x", "y", "z"]
    and not data.isnull().values.any()
    and data.duplicated().sum() == 0
    and valid
)

print("\n" + "=" * 45)

if passed:
    print("RESULT: DATASET VALIDATION PASSED")
else:
    print("RESULT: DATASET VALIDATION FAILED")

print("=" * 45)
