# AeroTwin – 3D Scaffolding

## Project Overview

AeroTwin is a turbine digital-twin project combining interactive 3D visualization with Physics-Informed Neural Network (PINN) development.

## Technologies Used

**Frontend**
- React
- Vite
- Three.js
- React Three Fiber
- React Three Drei
- JavaScript
- CSS

**Backend**
- Python
- NumPy
- Pandas
- Matplotlib

## Week 1 – 3D Scaffolding

### Implemented Features
- Interactive 3D turbine rotor with six curved blades.
- Automatic rotor rotation.
- Start, Stop and Reset controls.
- Adjustable rotation speed and live RPM display.
- 3D camera controls and studio lighting.
- Responsive control panel.
- Turbine information panel and blade interaction.

## Week 2 – Collocation Point Generation

### Objective

Generate random 3D spatial coordinates for use in the AeroTwin Physics-Informed Neural Network workflow.

### Implemented Features

1. Generated 10,000 random spatial coordinates (X, Y, Z).
2. Used NumPy for random coordinate generation.
3. Used Pandas to export coordinates into CSV format.
4. Created a 3D scatter plot using Matplotlib.
5. Developed a dataset validation script.
6. Exported coordinates into NumPy `.npy` format using float32.
7. Prepared the dataset for PyTorch and DeepXDE integration.

### Backend Structure

```text
backend/
├── collocation_points.py
├── validate_collocation_points.py
├── prepare_pinn_data.py
├── requirements.txt
└── generated/
    ├── collocation_points.csv
    ├── collocation_points_3d.png
    └── pinn_collocation_points.npy
```

### Dataset Information

| Property | Value |
|---|---|
| Total points | 10,000 |
| Coordinates | X, Y, Z |
| Domain | 0 to 1 |
| Array shape | (10000, 3) |
| Data type | float32 |
| Random seed | 42 |

**Note:** The current implementation generates points inside a normalized 3D cube. Filtering against the actual turbine CAD geometry is a future development task.

### Installation

Open the backend directory in PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Execute the Programs

Generate collocation points:

```powershell
python collocation_points.py
```

Validate the dataset:

```powershell
python validate_collocation_points.py
```

Prepare PINN data:

```powershell
python prepare_pinn_data.py
```

### Output Files

- `collocation_points.csv`
- `collocation_points_3d.png`
- `pinn_collocation_points.npy`

### Future Integration

- Geometry-aware collocation point generation.
- Integration with PyTorch and DeepXDE.
- Boundary-condition data preparation.
- Physics-equation residual evaluation.

## Conclusion

Week 1 established the interactive 3D turbine scaffolding. Week 2 implemented the Python-based collocation point generation, visualization, validation and PINN dataset preparation.
