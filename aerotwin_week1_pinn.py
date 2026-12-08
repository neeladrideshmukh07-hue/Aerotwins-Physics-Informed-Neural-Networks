"""
AeroTwin - Week 1: Scientific Machine Learning (PINN)
3D transient heat equation using PyTorch.

Install:
    pip install torch numpy matplotlib

Run:
    python aerotwin_week1_pinn.py

This is a demonstration model on a unit cube, not a turbine-specific
thermal simulation. The initial/boundary conditions and diffusivity
are illustrative assumptions because the project brief does not specify them.
"""

import math
import numpy as np
import torch
import torch.nn as nn
import matplotlib.pyplot as plt

# ----------------------- 1. Configuration -----------------------

torch.manual_seed(42)
np.random.seed(42)

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

ALPHA = 0.01       # Illustrative thermal diffusivity
EPOCHS = 3000      # Increase for more training
LEARNING_RATE = 1e-3

N_COLLOCATION = 1000
N_INITIAL = 256
N_BOUNDARY = 256

# ----------------------- 2. Neural network -----------------------

class PINN(nn.Module):
    """
    Input : x, y, z, t
    Output: temperature T
    """
    def __init__(self):
        super().__init__()
        self.network = nn.Sequential(
            nn.Linear(4, 64),
            nn.Tanh(),
            nn.Linear(64, 64),
            nn.Tanh(),
            nn.Linear(64, 64),
            nn.Tanh(),
            nn.Linear(64, 1)
        )

    def forward(self, inputs):
        return self.network(inputs)


model = PINN().to(DEVICE)


# ----------------------- 3. Initial condition -----------------------

def initial_temperature(x, y, z):
    """
    Illustrative initial temperature:
    T(x,y,z,0) = sin(pi*x) sin(pi*y) sin(pi*z)

    It is zero on all six faces of the unit cube.
    """
    return (
        torch.sin(math.pi * x)
        * torch.sin(math.pi * y)
        * torch.sin(math.pi * z)
    )


# ----------------------- 4. Generate training points -----------------------

def make_training_points():
    # PDE collocation points: random points inside the 3D domain and time.
    x_f = torch.rand(N_COLLOCATION, 1, device=DEVICE)
    y_f = torch.rand(N_COLLOCATION, 1, device=DEVICE)
    z_f = torch.rand(N_COLLOCATION, 1, device=DEVICE)
    t_f = torch.rand(N_COLLOCATION, 1, device=DEVICE)

    X_f = torch.cat((x_f, y_f, z_f, t_f), dim=1)
    X_f.requires_grad_(True)

    # Initial-condition points: t = 0.
    x_i = torch.rand(N_INITIAL, 1, device=DEVICE)
    y_i = torch.rand(N_INITIAL, 1, device=DEVICE)
    z_i = torch.rand(N_INITIAL, 1, device=DEVICE)
    t_i = torch.zeros(N_INITIAL, 1, device=DEVICE)

    X_i = torch.cat((x_i, y_i, z_i, t_i), dim=1)
    T_i = initial_temperature(x_i, y_i, z_i)

    # Boundary points: one coordinate is 0 or 1.
    n = N_BOUNDARY // 6
    boundary_points = []

    for axis in range(3):
        for side in (0.0, 1.0):
            points = torch.rand(n, 4, device=DEVICE)
            points[:, axis] = side
            points[:, 3] = torch.rand(n, device=DEVICE)
            boundary_points.append(points)

    X_b = torch.cat(boundary_points, dim=0)
    T_b = torch.zeros(X_b.shape[0], 1, device=DEVICE)

    return X_f, X_i, T_i, X_b, T_b


# ----------------------- 5. Physics equation (PDE residual) -----------------------

def heat_equation_residual(X):
    """
    PDE:
        dT/dt = alpha * (d2T/dx2 + d2T/dy2 + d2T/dz2)

    PINN residual:
        f = dT/dt - alpha * Laplacian(T)
    """
    T = model(X)

    # First derivatives with respect to x, y, z and t.
    gradients = torch.autograd.grad(
        T,
        X,
        grad_outputs=torch.ones_like(T),
        create_graph=True
    )[0]

    T_x = gradients[:, 0:1]
    T_y = gradients[:, 1:2]
    T_z = gradients[:, 2:3]
    T_t = gradients[:, 3:4]

    # Second spatial derivatives.
    T_xx = torch.autograd.grad(
        T_x, X, grad_outputs=torch.ones_like(T_x), create_graph=True
    )[0][:, 0:1]

    T_yy = torch.autograd.grad(
        T_y, X, grad_outputs=torch.ones_like(T_y), create_graph=True
    )[0][:, 1:2]

    T_zz = torch.autograd.grad(
        T_z, X, grad_outputs=torch.ones_like(T_z), create_graph=True
    )[0][:, 2:3]

    residual = T_t - ALPHA * (T_xx + T_yy + T_zz)
    return residual


# ----------------------- 6. Train the PINN -----------------------

optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)

X_f, X_i, T_i, X_b, T_b = make_training_points()
loss_history = []

print("Training AeroTwin Week 1 PINN...")
print("Device:", DEVICE)

for epoch in range(1, EPOCHS + 1):
    optimizer.zero_grad()

    # Physics loss: heat equation must be satisfied.
    pde_residual = heat_equation_residual(X_f)
    loss_pde = torch.mean(pde_residual ** 2)

    # Initial-condition loss.
    predicted_initial = model(X_i)
    loss_initial = torch.mean((predicted_initial - T_i) ** 2)

    # Boundary-condition loss.
    predicted_boundary = model(X_b)
    loss_boundary = torch.mean((predicted_boundary - T_b) ** 2)

    # Total PINN loss.
    loss = loss_pde + loss_initial + loss_boundary

    loss.backward()
    optimizer.step()

    loss_history.append(loss.item())

    if epoch % 250 == 0 or epoch == 1:
        print(
            f"Epoch {epoch:4d}/{EPOCHS} | "
            f"Total: {loss.item():.6e} | "
            f"PDE: {loss_pde.item():.6e} | "
            f"Initial: {loss_initial.item():.6e} | "
            f"Boundary: {loss_boundary.item():.6e}"
        )

print("Training completed.")


# ----------------------- 7. Test prediction -----------------------

def exact_temperature(x, y, z, t):
    """
    Analytical solution for this particular demonstration problem.
    It is used only to check the PINN prediction.
    """
    return (
        torch.exp(-3.0 * math.pi**2 * ALPHA * t)
        * torch.sin(math.pi * x)
        * torch.sin(math.pi * y)
        * torch.sin(math.pi * z)
    )


# Predict a 2D slice at z = 0.5 and t = 0.1.
grid_size = 50
x_values = np.linspace(0, 1, grid_size)
y_values = np.linspace(0, 1, grid_size)
XX, YY = np.meshgrid(x_values, y_values)

z_value = 0.5
time_value = 0.1

test_inputs = np.column_stack([
    XX.ravel(),
    YY.ravel(),
    np.full(XX.size, z_value),
    np.full(XX.size, time_value)
])

test_tensor = torch.tensor(
    test_inputs, dtype=torch.float32, device=DEVICE
)

model.eval()
with torch.no_grad():
    predicted = model(test_tensor).cpu().numpy().reshape(grid_size, grid_size)

# Analytical solution for comparison.
exact = (
    np.exp(-3.0 * math.pi**2 * ALPHA * time_value)
    * np.sin(math.pi * XX)
    * np.sin(math.pi * YY)
    * np.sin(math.pi * z_value)
)

mae = np.mean(np.abs(predicted - exact))
print(f"\nMean Absolute Error against analytical solution: {mae:.6f}")


# ----------------------- 8. Save results and plots -----------------------

plt.figure(figsize=(7, 5))
plt.plot(loss_history)
plt.yscale("log")
plt.xlabel("Epoch")
plt.ylabel("Total loss")
plt.title("AeroTwin Week 1 - PINN Training Loss")
plt.grid(True)
plt.tight_layout()
plt.savefig("week1_training_loss.png", dpi=150)

fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))

im1 = axes[0].contourf(XX, YY, predicted, levels=30, cmap="hot")
axes[0].set_title("PINN predicted temperature")
axes[0].set_xlabel("x")
axes[0].set_ylabel("y")
fig.colorbar(im1, ax=axes[0], label="Temperature")

im2 = axes[1].contourf(XX, YY, exact, levels=30, cmap="hot")
axes[1].set_title("Analytical reference temperature")
axes[1].set_xlabel("x")
axes[1].set_ylabel("y")
fig.colorbar(im2, ax=axes[1], label="Temperature")

plt.suptitle(f"Temperature at z={z_value}, t={time_value}")
plt.tight_layout()
plt.savefig("week1_temperature_comparison.png", dpi=150)
plt.show()

print("\nGenerated files:")
print("1. week1_training_loss.png")
print("2. week1_temperature_comparison.png")
print("\nWeek 1 Scientific ML implementation finished successfully.")
