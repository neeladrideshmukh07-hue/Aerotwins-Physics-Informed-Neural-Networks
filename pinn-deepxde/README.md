## Synthetic sensor data

`make_dataset.py` creates 200 mock sensor readings for the planned inverse problem (finding alpha).

- Positions and times are random points inside the unit cube, with time from 0 to 1.
- Temperatures come from the exact solution with alpha = 0.1.
- Random noise (standard deviation 0.01) is added to imitate real sensors.
- Output: `sensor_data.csv` with columns x, y, z, t, temperature.

Run: `py make_dataset.py` from inside the pinn-deepxde folder.

This is synthetic data, not real engine measurements. The inverse model has not been trained on it yet.