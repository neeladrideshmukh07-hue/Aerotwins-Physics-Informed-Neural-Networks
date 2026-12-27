"""
AeroTwin – Mock Sensor Implementation
-------------------------------------
Simulates telemetry for an aircraft engine / aerospace digital-twin prototype.

Features
- Generates realistic-looking mock sensor readings.
- Supports normal operation and fault injection.
- Writes every reading to a CSV file.
- Can be imported and used by another Python module.

Run examples:
    python aero_twin_mock_sensors.py
    python aero_twin_mock_sensors.py --duration 60 --interval 1
    python aero_twin_mock_sensors.py --fault overheat --duration 30
    python aero_twin_mock_sensors.py --fault high_vibration --output test_run.csv

This is simulated data for development and demonstration only. It is not
connected to real aircraft hardware and must not be used for flight decisions.
"""

from __future__ import annotations

import argparse
import csv
import math
import random
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional


@dataclass
class SensorReading:
    timestamp: str
    engine_rpm: float
    temperature_c: float
    pressure_kpa: float
    vibration_mm_s: float
    fuel_flow_kg_s: float
    airflow_kg_s: float
    oil_pressure_kpa: float
    status: str


class MockSensor:
    """Represents one simulated sensor."""

    def __init__(self, name: str, noise: float = 0.5):
        self.name = name
        self.noise = noise

    def read(self, actual_value: float) -> float:
        """Return a noisy measurement of the supplied simulated value."""
        return round(actual_value + random.gauss(0, self.noise), 2)


class AeroTwinSensorSimulator:
    """Creates mock engine telemetry and supports simple fault scenarios."""

    VALID_FAULTS = {
        "none",
        "overheat",
        "high_vibration",
        "pressure_drop",
        "sensor_dropout",
    }

    def __init__(self, fault: str = "none", seed: Optional[int] = None):
        if fault not in self.VALID_FAULTS:
            raise ValueError(
                f"Unknown fault '{fault}'. Choose from: "
                + ", ".join(sorted(self.VALID_FAULTS))
            )

        if seed is not None:
            random.seed(seed)

        self.fault = fault
        self.start_time = time.time()

        self.sensors = {
            "rpm": MockSensor("RPM", noise=18),
            "temperature": MockSensor("Temperature", noise=1.2),
            "pressure": MockSensor("Pressure", noise=1.5),
            "vibration": MockSensor("Vibration", noise=0.08),
            "fuel_flow": MockSensor("Fuel flow", noise=0.025),
            "airflow": MockSensor("Airflow", noise=0.12),
            "oil_pressure": MockSensor("Oil pressure", noise=2.0),
        }

    def generate_reading(self, elapsed_seconds: Optional[float] = None) -> SensorReading:
        """Generate one complete set of simulated sensor readings."""
        if elapsed_seconds is None:
            elapsed_seconds = time.time() - self.start_time

        # Simulated operating point with small periodic variation.
        cycle = math.sin(elapsed_seconds / 8.0)
        rpm_actual = 7200 + 250 * cycle
        temperature_actual = 680 + 12 * cycle
        pressure_actual = 245 + 4 * cycle
        vibration_actual = 2.2 + 0.15 * abs(cycle)
        fuel_flow_actual = 0.42 + 0.025 * cycle
        airflow_actual = 18.5 + 0.8 * cycle
        oil_pressure_actual = 410 + 8 * cycle

        # Fault injection changes the simulated physical behaviour.
        if self.fault == "overheat":
            temperature_actual += min(120, elapsed_seconds * 2.5)
        elif self.fault == "high_vibration":
            vibration_actual += 3.5
        elif self.fault == "pressure_drop":
            pressure_actual -= 55
            oil_pressure_actual -= 35

        values = {
            "engine_rpm": self.sensors["rpm"].read(rpm_actual),
            "temperature_c": self.sensors["temperature"].read(temperature_actual),
            "pressure_kpa": self.sensors["pressure"].read(pressure_actual),
            "vibration_mm_s": self.sensors["vibration"].read(vibration_actual),
            "fuel_flow_kg_s": self.sensors["fuel_flow"].read(fuel_flow_actual),
            "airflow_kg_s": self.sensors["airflow"].read(airflow_actual),
            "oil_pressure_kpa": self.sensors["oil_pressure"].read(oil_pressure_actual),
        }

        # Simulate a disconnected/failing temperature sensor.
        if self.fault == "sensor_dropout" and int(elapsed_seconds) % 5 == 0:
            values["temperature_c"] = float("nan")

        status = self.check_health(values)
        return SensorReading(
            timestamp=datetime.now(timezone.utc).isoformat(timespec="seconds"),
            **values,
            status=status,
        )

    @staticmethod
    def check_health(values: dict) -> str:
        """Basic demonstration thresholds; tune these for your own model."""
        if math.isnan(values["temperature_c"]):
            return "WARNING: TEMPERATURE SENSOR DROPOUT"
        if values["temperature_c"] > 760:
            return "WARNING: HIGH TEMPERATURE"
        if values["vibration_mm_s"] > 4.5:
            return "WARNING: HIGH VIBRATION"
        if values["pressure_kpa"] < 205:
            return "WARNING: LOW PRESSURE"
        if values["oil_pressure_kpa"] < 350:
            return "WARNING: LOW OIL PRESSURE"
        return "NORMAL"


def save_reading(writer: csv.DictWriter, reading: SensorReading) -> None:
    writer.writerow(asdict(reading))


def run_simulation(
    duration: int,
    interval: float,
    output_file: str,
    fault: str = "none",
    seed: Optional[int] = None,
) -> None:
    """Run the simulator and save telemetry rows to a CSV file."""
    if duration <= 0:
        raise ValueError("Duration must be greater than zero.")
    if interval <= 0:
        raise ValueError("Interval must be greater than zero.")

    simulator = AeroTwinSensorSimulator(fault=fault, seed=seed)
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = list(SensorReading.__dataclass_fields__.keys())
    end_time = time.monotonic() + duration

    print("AeroTwin mock sensor simulation started")
    print(f"Fault scenario: {fault}")
    print(f"Saving telemetry to: {output_path.resolve()}")
    print("-" * 82)

    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()

        while time.monotonic() < end_time:
            reading = simulator.generate_reading()
            save_reading(writer, reading)
            csv_file.flush()

            print(
                f"{reading.timestamp} | "
                f"RPM: {reading.engine_rpm:7.1f} | "
                f"Temp: {reading.temperature_c:7.2f} C | "
                f"Pressure: {reading.pressure_kpa:7.2f} kPa | "
                f"Vibration: {reading.vibration_mm_s:5.2f} mm/s | "
                f"{reading.status}"
            )
            time.sleep(interval)

    print("-" * 82)
    print(f"Simulation complete. CSV saved at: {output_path.resolve()}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="AeroTwin mock engine sensor simulator"
    )
    parser.add_argument(
        "--duration", type=int, default=20,
        help="Simulation duration in seconds (default: 20)",
    )
    parser.add_argument(
        "--interval", type=float, default=1.0,
        help="Seconds between readings (default: 1.0)",
    )
    parser.add_argument(
        "--output", default="aerotwin_sensor_data.csv",
        help="CSV output filename",
    )
    parser.add_argument(
        "--fault",
        choices=sorted(AeroTwinSensorSimulator.VALID_FAULTS),
        default="none",
        help="Optional fault scenario to simulate",
    )
    parser.add_argument(
        "--seed", type=int, default=None,
        help="Optional random seed for repeatable sensor noise",
    )

    args = parser.parse_args()
    run_simulation(
        duration=args.duration,
        interval=args.interval,
        output_file=args.output,
        fault=args.fault,
        seed=args.seed,
    )


if __name__ == "__main__":
    main()
