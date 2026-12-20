import os
os.environ["DDE_BACKEND"] = "pytorch"
import numpy as np
import torch
import deepxde as dde

alpha = 0.1  # thermal diffusivity (Week 3 will make this unknown)

# Custom physics loss: du/dt - alpha * (u_xx + u_yy + u_zz) = 0
def pde(x, u):
    # x columns are (x, y, z, t)
    g = torch.autograd.grad(u, x, torch.ones_like(u), create_graph=True)[0]
    u_x, u_y, u_z, u_t = g[:, 0:1], g[:, 1:2], g[:, 2:3], g[:, 3:4]

    def d(f, i):  # derivative of f with respect to column i of x
        return torch.autograd.grad(f, x, torch.ones_like(f), create_graph=True)[0][:, i:i+1]

    return u_t - alpha * (d(u_x, 0) + d(u_y, 1) + d(u_z, 2))

geom = dde.geometry.Cuboid([0, 0, 0], [1, 1, 1])   # simple block for now
geomtime = dde.geometry.GeometryXTime(geom, dde.geometry.TimeDomain(0, 1))

bc = dde.icbc.DirichletBC(geomtime, lambda x: 0, lambda _, on_boundary: on_boundary)
ic = dde.icbc.IC(
    geomtime,
    lambda x: np.sin(np.pi * x[:, 0:1]) * np.sin(np.pi * x[:, 1:2]) * np.sin(np.pi * x[:, 2:3]),
    lambda _, on_initial: on_initial,
)

data = dde.data.TimePDE(geomtime, pde, [bc, ic],
                        num_domain=4000, num_boundary=800, num_initial=800)

net = dde.nn.FNN([4] + [50] * 4 + [1], "tanh", "Glorot normal")
model = dde.Model(data, net)
model.compile("adam", lr=1e-3)
model.train(iterations=6000)
model.compile("L-BFGS")
model.train()

# Physics audit: compare with the exact solution at new random points
X = geomtime.random_points(2000)
pred = model.predict(X)
exact = (np.exp(-3 * alpha * np.pi**2 * X[:, 3:4])
         * np.sin(np.pi * X[:, 0:1]) * np.sin(np.pi * X[:, 1:2]) * np.sin(np.pi * X[:, 2:3]))
print("Relative L2 error:", dde.metrics.l2_relative_error(exact, pred))