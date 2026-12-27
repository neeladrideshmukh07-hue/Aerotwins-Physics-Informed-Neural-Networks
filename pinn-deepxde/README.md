# Heat equation PINN

`deepxde_heat.py` trains a physics-informed neural network for the 3D heat equation on a unit cube, using DeepXDE and PyTorch.

Run: `py deepxde_heat.py`

Result: relative L2 error of 0.003 against the exact solution.

Limitation: it is not yet trained on the turbine blade shape.