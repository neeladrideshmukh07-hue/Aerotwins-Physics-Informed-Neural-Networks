import os
os.environ["DDE_BACKEND"] = "pytorch"
import numpy as np
import torch
import deepxde as dde

# Unknown thermal diffusivity: the network will LEARN this value.
# The sensor data was generated with alpha = 0.1, but we start from a wrong guess.
alpha = dde.Variable(0.5)

# Same physics loss as before, but alpha is now a trainable variable
def pde(x, u):
    g = torch.autograd.grad(u, x, torch.ones_like(u), create_graph=True)[0]
    u_x, u_y, u_z, u_t = g[:, 0:1], g[:, 1:2], g[:, 2:3], g[:, 3:4]

    def d(f, i):
        return torch.autograd.grad(f, x, torch.ones_like(f), create_graph=True)[0][:, i:i+1]

    return u_t - alpha * (d(u_x, 0) + d(u_y, 1) + d(u_z, 2))

# Load the mock sensor readings: columns are x, y, z, t, temperature
data_file = np.loadtxt("sensor_data.csv", delimiter=",", skiprows=1)
points = data_file[:, 0:4]
values = data_file[:, 4:5]

geom = dde.geometry.Cuboid([0, 0, 0], [1, 1, 1])
geomtime = dde.geometry.GeometryXTime(geom, dde.geometry.TimeDomain(0, 1))

bc = dde.icbc.DirichletBC(geomtime, lambda x: 0, lambda _, on_boundary: on_boundary)
ic = dde.icbc.IC(
    geomtime,
    lambda x: np.sin(np.pi * x[:, 0:1]) * np.sin(np.pi * x[:, 1:2]) * np.sin(np.pi * x[:, 2:3]),
    lambda _, on_initial: on_initial,
)
# The sensor readings are one more condition: the network must match them
observe = dde.icbc.PointSetBC(points, values, component=0)

data = dde.data.TimePDE(geomtime, pde, [bc, ic, observe],
                        num_domain=2000, num_boundary=400, num_initial=400,
                        anchors=points)

net = dde.nn.FNN([4] + [50] * 4 + [1], "tanh", "Glorot normal")
model = dde.Model(data, net)
model.compile("adam", lr=1e-3, external_trainable_variables=[alpha])

# Record alpha while training
tracker = dde.callbacks.VariableValue(alpha, period=500, filename="alpha_history.dat")
model.train(iterations=4000, callbacks=[tracker])

learned = alpha.item()
print(f"True alpha: 0.1 | Starting guess: 0.5 | Learned alpha: {learned:.4f}")
print(f"Error: {abs(learned - 0.1) / 0.1 * 100:.1f}%")