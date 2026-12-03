"""Cleaning, missing-value handling and outlier flagging."""
import pandas as pd

NUMERIC = ["temperature", "humidity", "light_intensity", "smoke_level", "motion"]
REQUIRED = ["timestamp", "room"] + NUMERIC

# Values outside these limits are impossible in this simulation and are rejected.
VALID_RANGE = {"temperature": (-10, 80), "humidity": (0, 100), "light_intensity": (0, 2000),
               "smoke_level": (0, 100), "motion": (0, 1)}

# Values outside these limits are possible but unusual, so they are only flagged.
USUAL_RANGE = {"temperature": (15, 45), "humidity": (20, 85), "light_intensity": (0, 1000),
               "smoke_level": (0, 60)}


def preprocess(raw):
    """Return (clean_dataframe, summary_of_changes)."""
    missing_columns = [c for c in REQUIRED if c not in raw.columns]
    if missing_columns:
        raise ValueError(f"CSV is missing columns: {', '.join(missing_columns)}")

    df = raw.copy()
    total = len(df)
    df = df.drop_duplicates()
    duplicates = total - len(df)

    # Reject malformed values (text where a number or time is expected).
    bad = pd.Series(False, index=df.index)
    for col in NUMERIC:
        converted = pd.to_numeric(df[col], errors="coerce")
        bad |= converted.isna() & df[col].notna()
        df[col] = converted
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    bad |= df["timestamp"].isna() | df["room"].isna()

    # Reject impossible values.
    for col, (low, high) in VALID_RANGE.items():
        bad |= df[col].notna() & ~df[col].between(low, high)
    bad |= df["motion"].notna() & ~df["motion"].isin([0, 1])
    rejected = int(bad.sum())
    df = df[~bad].sort_values(["room", "timestamp"])

    # Fill missing readings with the previous valid value from the same room.
    missing = int(df[NUMERIC].isna().sum().sum())
    df[NUMERIC] = df.groupby("room")[NUMERIC].ffill()
    before = len(df)
    df = df.dropna(subset=NUMERIC)  # no previous value available
    unfilled = before - len(df)

    df["motion"] = df["motion"].astype(int)
    df["outlier"] = False
    for col, (low, high) in USUAL_RANGE.items():
        df["outlier"] |= ~df[col].between(low, high)

    summary = {"input_rows": total, "duplicates_removed": duplicates, "invalid_rows_rejected": rejected,
               "missing_values_found": missing, "rows_dropped_unfillable": unfilled,
               "outliers_flagged": int(df["outlier"].sum()), "output_rows": len(df)}
    return df.sort_values(["timestamp", "room"]).reset_index(drop=True), summary
