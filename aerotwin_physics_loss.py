"""
AeroTwin Week 1 — Physics-Informed Neural Network (PINN)
Custom physics loss using native PyTorch autograd.

Governing equation (3D transient heat equation):
    dT/dt = alpha * (d²T/dx² + d²T/dy² + d²T/dz²)

The network takes [x, y, z, t] and predicts temperature T.
This module computes the PDE residual and its mean-squared physics loss.

Important:
- Coordinates must be physical (or consistently scaled) coordinates.
- alpha must use units consistent with x, y, z, and t.
- The model should be a pointwise MLP. The derivative calculation assumes
  each output sample depends on its own input row, not on other batch rows.
"""

from __future__ import annotations

from typing import Dict, Tuple, Union

import torch
from torch import Tensor, nn


Scalar = Union[float, int, Tensor]


def _as_column_temperature(prediction: Tensor, batch_size: int) -> Tensor:
    """Convert model output to shape (N, 1) and validate it."""
    if prediction.ndim == 1:
        prediction = prediction.unsqueeze(1)

    if prediction.ndim != 2 or prediction.shape != (batch_size, 1):
        raise ValueError(
            "The PINN must return one temperature value per coordinate row; "
            f"expected shape ({batch_size}, 1), got {tuple(prediction.shape)}."
        )
    return prediction


def heat_equation_residual(
    model: nn.Module,
    coordinates: Tensor,
    alpha: Scalar,
) -> Tuple[Tensor, Tensor]:
    """
    Calculate the 3D transient heat-equation residual with autograd.

    Args:
        model: PINN mapping (N, 4) coordinates [x, y, z, t] to (N, 1) T.
        coordinates: Tensor of shape (N, 4), ordered [x, y, z, t].
        alpha: Thermal diffusivity, k / (rho * Cp), as a scalar or scalar Tensor.

    Returns:
        residual: PDE residual with shape (N, 1):
            r = T_t - alpha * (T_xx + T_yy + T_zz)
        temperature: Predicted temperature, shape (N, 1).

    Note:
        create_graph=True is required so that second derivatives remain
        differentiable and the physics loss can backpropagate to model weights.
    """
    if coordinates.ndim != 2 or coordinates.shape[1] != 4:
        raise ValueError(
            "coordinates must have shape (N, 4) in [x, y, z, t] order."
        )
    if not coordinates.is_floating_point():
        raise TypeError("coordinates must use a floating-point dtype.")

    # Make a differentiable copy without disconnecting it from its values.
    coords = coordinates.detach().clone().requires_grad_(True)

    temperature = _as_column_temperature(model(coords), coords.shape[0])

    # First derivatives: [dT/dx, dT/dy, dT/dz, dT/dt].
    first_derivatives = torch.autograd.grad(
        outputs=temperature,
        inputs=coords,
        grad_outputs=torch.ones_like(temperature),
        create_graph=True,
        retain_graph=True,
    )[0]

    dT_dx = first_derivatives[:, 0:1]
    dT_dy = first_derivatives[:, 1:2]
    dT_dz = first_derivatives[:, 2:3]
    dT_dt = first_derivatives[:, 3:4]

    # Second spatial derivatives.
    d2T_dx2 = torch.autograd.grad(
        dT_dx,
        coords,
        grad_outputs=torch.ones_like(dT_dx),
        create_graph=True,
        retain_graph=True,
    )[0][:, 0:1]

    d2T_dy2 = torch.autograd.grad(
        dT_dy,
        coords,
        grad_outputs=torch.ones_like(dT_dy),
        create_graph=True,
        retain_graph=True,
    )[0][:, 1:2]

    d2T_dz2 = torch.autograd.grad(
        dT_dz,
        coords,
        grad_outputs=torch.ones_like(dT_dz),
        create_graph=True,
        retain_graph=True,
    )[0][:, 2:3]

    if not isinstance(alpha, Tensor):
        alpha = torch.tensor(
            alpha, dtype=coords.dtype, device=coords.device
        )
    else:
        alpha = alpha.to(dtype=coords.dtype, device=coords.device)

    laplacian_T = d2T_dx2 + d2T_dy2 + d2T_dz2
    residual = dT_dt - alpha * laplacian_T

    return residual, temperature


def physics_loss(
    model: nn.Module,
    collocation_points: Tensor,
    alpha: Scalar,
    reduction: str = "mean",
) -> Tensor:
    """
    Custom PINN physics loss: mean/sum/squared residual of the heat PDE.

    L_physics = mean((T_t - alpha * Laplacian(T))²)
    """
    residual, _ = heat_equation_residual(
        model=model,
        coordinates=collocation_points,
        alpha=alpha,
    )

    squared_residual = residual.square()

    if reduction == "mean":
        return squared_residual.mean()
    if reduction == "sum":
        return squared_residual.sum()
    if reduction == "none":
        return squared_residual

    raise ValueError("reduction must be 'mean', 'sum', or 'none'.")


def total_pinn_loss(
    model: nn.Module,
    collocation_points: Tensor,
    initial_points: Tensor,
    initial_temperature: Tensor,
    boundary_points: Tensor,
    boundary_temperature: Tensor,
    alpha: Scalar,
    lambda_physics: float = 1.0,
    lambda_initial: float = 1.0,
    lambda_boundary: float = 1.0,
) -> Tuple[Tensor, Dict[str, Tensor]]:
    """
    Combine PDE, initial-condition, and boundary-condition losses.

    L_total = lambda_p * L_physics
            + lambda_i * L_initial
            + lambda_b * L_boundary

    initial_points and boundary_points each have columns [x, y, z, t].
    Their target temperatures should have shape (N,) or (N, 1).
    """
    loss_physics = physics_loss(model, collocation_points, alpha)

    predicted_initial = _as_column_temperature(
        model(initial_points), initial_points.shape[0]
    )
    target_initial = initial_temperature.reshape(-1, 1).to(
        device=predicted_initial.device, dtype=predicted_initial.dtype
    )
    loss_initial = torch.mean((predicted_initial - target_initial) ** 2)

    predicted_boundary = _as_column_temperature(
        model(boundary_points), boundary_points.shape[0]
    )
    target_boundary = boundary_temperature.reshape(-1, 1).to(
        device=predicted_boundary.device, dtype=predicted_boundary.dtype
    )
    loss_boundary = torch.mean((predicted_boundary - target_boundary) ** 2)

    loss_total = (
        lambda_physics * loss_physics
        + lambda_initial * loss_initial
        + lambda_boundary * loss_boundary
    )

    components = {
        "total": loss_total,
        "physics": loss_physics,
        "initial": loss_initial,
        "boundary": loss_boundary,
    }
    return loss_total, components


class AeroTwinPINN(nn.Module):
    """Simple fully connected Tanh network: (x,y,z,t) -> temperature."""

    def __init__(self, input_dim: int = 4, hidden_dim: int = 64, num_hidden: int = 4):
        super().__init__()
        layers = [nn.Linear(input_dim, hidden_dim), nn.Tanh()]
        for _ in range(num_hidden - 1):
            layers.extend([nn.Linear(hidden_dim, hidden_dim), nn.Tanh()])
        layers.append(nn.Linear(hidden_dim, 1))
        self.network = nn.Sequential(*layers)

    def forward(self, coordinates: Tensor) -> Tensor:
        return self.network(coordinates)


def example_training_step() -> None:
    """Minimal runnable example showing physics loss and weight backpropagation."""
    torch.manual_seed(7)

    model = AeroTwinPINN()
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)

    # Example collocation points in a unit cube and a unit time interval.
    # Replace these random points and alpha with AeroTwin's actual domain/data.
    collocation_points = torch.rand(256, 4)

    # Example initial and boundary samples. The zero targets below are
    # illustrative only; use the project's actual initial/boundary conditions.
    initial_points = torch.rand(64, 4)
    initial_points[:, 3] = 0.0
    initial_temperature = torch.zeros(64, 1)

    boundary_points = torch.rand(64, 4)
    boundary_temperature = torch.zeros(64, 1)

    thermal_diffusivity = 1.0  # Replace with k / (rho * Cp), in consistent units.

    optimizer.zero_grad()
    total_loss, losses = total_pinn_loss(
        model=model,
        collocation_points=collocation_points,
        initial_points=initial_points,
        initial_temperature=initial_temperature,
        boundary_points=boundary_points,
        boundary_temperature=boundary_temperature,
        alpha=thermal_diffusivity,
    )
    total_loss.backward()
    optimizer.step()

    print(
        "total={:.6e}, physics={:.6e}, initial={:.6e}, boundary={:.6e}".format(
            losses["total"].item(),
            losses["physics"].item(),
            losses["initial"].item(),
            losses["boundary"].item(),
        )
    )


if __name__ == "__main__":
    example_training_step()
