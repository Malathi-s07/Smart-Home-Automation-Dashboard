# Simulated Smart Home Automation Dashboard

Designing a simulated smart home automation dashboard using a simulated sensor-fusion algorithm.
AI mini project (AL23311) by Malathi S, AI & DS.

## Features
- Simulated temperature, humidity, light, motion and smoke readings for three rooms
- Preprocessing: duplicate removal, invalid-row rejection, forward fill, outlier flags
- Weighted sensor fusion with rule-based light, fan and alert decisions
- Live dashboard with start, pause, reset and manual override
- Statistics, charts and rule-validation tests

## Run
Needs Python 3.9 or newer.

    python -m venv .venv
    .venv\Scripts\activate        # Windows
    source .venv/bin/activate     # macOS / Linux
    pip install -r requirements.txt
    streamlit run app.py

Run the tests with `python test_fusion.py`.
Recreate the dataset with `python sensors.py`.

## Fusion logic
| Output | Rule |
|---|---|
| Light ON | motion and light below 150 lux |
| Fan ON | 0.7 × temperature (20–40 °C) + 0.3 × humidity (30–90 %) is at least 0.60 |
| EMERGENCY | smoke at least 60, or 0.7 × smoke (0–100) + 0.3 × temperature (25–60 °C) is at least 0.60 |
| WARNING | that fire score is at least 0.35 |

In an emergency the fan is forced OFF and the light ON. Manual override changes the displayed light and fan states.

All values are normalized to 0–1 before weighting. This is a software-only simulation and not a safety system.
