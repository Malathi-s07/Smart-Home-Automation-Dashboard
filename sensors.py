"""Simulated sensor source. No physical hardware is used."""
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

ROOMS = ["Living Room", "Bedroom", "Kitchen"]

# Each scenario gives a (low, high) range per sensor and the chance of motion.
SCENARIOS = {
    "Normal": {"temperature": (22, 28), "humidity": (40, 60), "light_intensity": (250, 700),
               "smoke_level": (0, 10), "motion": 0.3},
    "Dark room with motion": {"temperature": (22, 27), "humidity": (40, 60), "light_intensity": (5, 100),
                              "smoke_level": (0, 10), "motion": 0.95},
    "High temperature": {"temperature": (34, 40), "humidity": (60, 80), "light_intensity": (250, 700),
                         "smoke_level": (0, 10), "motion": 0.6},
    "Smoke emergency": {"temperature": (40, 55), "humidity": (25, 45), "light_intensity": (100, 400),
                        "smoke_level": (65, 95), "motion": 0.5},
}


def generate_reading(room, scenario, rng, timestamp=None):
    """Return one simulated reading as a dictionary."""
    s = SCENARIOS[scenario]
    reading = {"timestamp": timestamp or datetime.now().replace(microsecond=0), "room": room}
    for name in ("temperature", "humidity", "light_intensity", "smoke_level"):
        reading[name] = round(float(rng.uniform(*s[name])), 1)
    reading["motion"] = int(rng.random() < s["motion"])
    return reading


def generate_dataset(records_per_room=200, seed=42, interval_seconds=60):
    """Create a reproducible dataset that cycles through all scenarios."""
    rng = np.random.default_rng(seed)
    start = datetime(2026, 1, 1)
    names = list(SCENARIOS)
    rows = []
    for i in range(records_per_room):
        scenario = names[i * len(names) // records_per_room]
        for room in ROOMS:
            row = generate_reading(room, scenario, rng, start + timedelta(seconds=i * interval_seconds))
            row["scenario"] = scenario
            rows.append(row)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = generate_dataset()
    df.to_csv("data/sensor_data.csv", index=False)
    print(f"Saved data/sensor_data.csv with {len(df)} rows and {len(df.columns)} columns")
