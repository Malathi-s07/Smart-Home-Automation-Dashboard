"""Sensor-fusion and rule-based decision logic.

All thresholds and weights are simulation assumptions, not safety standards.
"""
import pandas as pd

LIGHT_THRESHOLD = 150      # lux: below this the room counts as dark
HEAT_THRESHOLD = 0.60      # fan turns on at or above this heat score
SMOKE_EMERGENCY = 60       # smoke level that raises an alert on its own
FIRE_EMERGENCY = 0.60      # combined smoke + temperature score
FIRE_WARNING = 0.35


def normalize(value, low, high):
    """Scale a reading to the 0-1 range."""
    return min(max((value - low) / (high - low), 0.0), 1.0)


def heat_score(temperature, humidity):
    return 0.7 * normalize(temperature, 20, 40) + 0.3 * normalize(humidity, 30, 90)


def fire_score(smoke_level, temperature):
    return 0.7 * normalize(smoke_level, 0, 100) + 0.3 * normalize(temperature, 25, 60)


def decide(reading):
    """Fuse one reading into device states, with the reason for each action."""
    heat = heat_score(reading["temperature"], reading["humidity"])
    fire = fire_score(reading["smoke_level"], reading["temperature"])
    dark = reading["light_intensity"] < LIGHT_THRESHOLD
    motion = bool(reading["motion"])
    reasons = []

    light = "ON" if motion and dark else "OFF"
    if light == "ON":
        reasons.append("Light ON: motion detected in a dark room")

    fan = "ON" if heat >= HEAT_THRESHOLD else "OFF"
    if fan == "ON":
        reasons.append(f"Fan ON: heat score {heat:.2f} is at least {HEAT_THRESHOLD:.2f}")

    if reading["smoke_level"] >= SMOKE_EMERGENCY or fire >= FIRE_EMERGENCY:
        alert = "EMERGENCY"
        fan = "OFF"  # do not spread smoke
        light = "ON"  # help people see the way out
        reasons.append(f"EMERGENCY: smoke {reading['smoke_level']:.0f}, fire score {fire:.2f} "
                       "(fan forced OFF, light forced ON)")
    elif fire >= FIRE_WARNING:
        alert = "WARNING"
        reasons.append(f"WARNING: fire score {fire:.2f} is at least {FIRE_WARNING:.2f}")
    else:
        alert = "NORMAL"

    return {"light_status": light, "fan_status": fan, "alert_status": alert,
            "heat_score": round(heat, 2), "fire_score": round(fire, 2),
            "reason": "; ".join(reasons) or "All readings are within normal limits"}


def apply_fusion(df):
    """Add device states to every row of a dataframe."""
    decisions = pd.DataFrame([decide(r) for r in df.to_dict("records")], index=df.index)
    return pd.concat([df.drop(columns=decisions.columns, errors="ignore"), decisions], axis=1)
