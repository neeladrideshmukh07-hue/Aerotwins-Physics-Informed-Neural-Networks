import json, time, torch

# Same layer sizes as deepxde_heat.py (untrained: measures speed only)
layers = [torch.nn.Linear(4, 50), torch.nn.Tanh()]
for _ in range(3):
    layers += [torch.nn.Linear(50, 50), torch.nn.Tanh()]
layers += [torch.nn.Linear(50, 1)]
net = torch.nn.Sequential(*layers)

x = torch.rand(10000, 4)
with torch.no_grad():
    for _ in range(5):
        net(x)
    start = time.perf_counter()
    for _ in range(50):
        net(x)
    seconds = (time.perf_counter() - start) / 50

print(f"Predicting 10000 points took {seconds * 1000:.2f} ms on CPU")
with open("benchmark.json", "w") as f:
    json.dump({"points": 10000, "device": "CPU", "pinn_seconds": seconds}, f)