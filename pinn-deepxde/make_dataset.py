import numpy as np

alpha = 0.1
rng = np.random.default_rng(0)
n = 200  # number of mock sensor readings

xyz = rng.random((n, 3))   # positions in the unit cube
t = rng.random((n, 1))     # times from 0 to 1
exact = np.exp(-3 * alpha * np.pi**2 * t) * np.prod(np.sin(np.pi * xyz), axis=1, keepdims=True)
noisy = exact + rng.normal(0, 0.01, exact.shape)  # sensor noise

np.savetxt("sensor_data.csv", np.hstack([xyz, t, noisy]), delimiter=",",
           header="x,y,z,t,temperature", comments="")
print("Saved", n, "synthetic readings to sensor_data.csv")