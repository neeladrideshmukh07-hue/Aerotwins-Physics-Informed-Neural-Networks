import os, json
os.environ["DDE_BACKEND"] = "pytorch"
import numpy as np
import torch
import deepxde as dde

alpha = 0.1

def pde(x, u):
    g = torch.autograd.grad(u, x, torch.ones_like(u), create_graph=True)[0]
    u_x, u_y, u_z, u_t = g[:, 0:1], g[:, 1:2], g[:, 2:3], g[:, 3:4]

    def d(f, i):
        return torch.autograd.grad(f, x, torch.ones_like(f), create_graph=True)[0][:, i:i+1]

    return u_t - alpha * (d(u_x, 0) + d(u_y, 1) + d(u_z, 2))

geom = dde.geometry.Cuboid([0, 0, 0], [1, 1, 1])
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

# Predict along the centre line of the cube (x = z = 0.5), over height y and time t.
# The viewer maps blade height to y, and its 10 seconds to t = 0..1.
heights = np.linspace(0, 1, 41)
times = np.linspace(0, 10, 101)
temps = []
for s in times:
    n = len(heights)
    X = np.column_stack([np.full(n, 0.5), heights, np.full(n, 0.5), np.full(n, s / 10)])
    u = model.predict(X).flatten()
    temps.append((300 + 600 * np.clip(u, 0, 1)).round(1).tolist())   # scale to 300-900 K

out = os.path.join("..", "turbine-blade", "public", "predictions.json")
with open(out, "w") as f:
    json.dump({"heights": heights.tolist(), "times": times.tolist(), "temps": temps}, f)
print("Saved", out)