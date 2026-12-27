#!/usr/bin/env python3
"""Rolling-average alert engine for fictional SWYNEX energy-monitoring data."""
from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd

ROLLING_WINDOW = 3                 # latest 3 readings per sensor
MIN_PERIODS = 3                    # require 3 valid watt readings
WARNING_AVG_WATTS = 400.0
CRITICAL_AVG_WATTS = 450.0
REQUIRED_COLUMNS = ["timestamp", "sensor_id", "watts", "voltage", "status"]


def analyze_readings(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {', '.join(missing_cols)}")
    if df.empty:
        raise ValueError("Input contains no readings.")
    work = df.copy()
    work["timestamp"] = pd.to_datetime(work["timestamp"], utc=True, errors="coerce")
    if work["timestamp"].isna().any():
        raise ValueError("timestamp must contain valid ISO-8601 values.")
    if work["sensor_id"].isna().any() or work["sensor_id"].astype(str).str.strip().eq("").any():
        raise ValueError("sensor_id is required.")
    for col in ["watts", "voltage"]:
        work[col] = pd.to_numeric(work[col], errors="coerce")
        if (work[col].dropna() < 0).any():
            raise ValueError(f"{col} must be non-negative.")

    work["_source_row"] = range(1, len(work) + 1)
    work = work.sort_values(["sensor_id", "timestamp", "_source_row"], kind="stable")
    work["rolling_avg_watts_3"] = work.groupby("sensor_id", sort=False)["watts"].transform(
        lambda s: s.rolling(window=ROLLING_WINDOW, min_periods=MIN_PERIODS).mean()
    )
    work["rolling_status"] = "INSUFFICIENT_HISTORY"
    valid = work["rolling_avg_watts_3"].notna()
    work.loc[valid, "rolling_status"] = "NORMAL"
    work.loc[valid & (work["rolling_avg_watts_3"] >= WARNING_AVG_WATTS), "rolling_status"] = "WARNING"
    work.loc[valid & (work["rolling_avg_watts_3"] >= CRITICAL_AVG_WATTS), "rolling_status"] = "CRITICAL"
    work["timestamp"] = work["timestamp"].dt.strftime("%Y-%m-%dT%H:%M:%SZ")

    alert_rows = []
    for _, row in work.iterrows():
        watts, voltage = row["watts"], row["voltage"]
        quality = str(row.get("quality_flag", "COMPLETE")).upper()
        missing = []
        if pd.isna(watts): missing.append("watts")
        if pd.isna(voltage): missing.append("voltage")
        if quality == "MISSING" and not missing: missing.append("one_or_more_measurements")
        base = {"timestamp": row["timestamp"], "sensor_id": str(row["sensor_id"]), "source_row": int(row["_source_row"])}
        if missing:
            alert_rows.append({**base, "alert_type": "DATA_QUALITY_MISSING", "severity": "WARNING",
                "observed_value": "|".join(missing), "threshold": "watts and voltage expected",
                "rolling_avg_watts_3": row["rolling_avg_watts_3"],
                "message": "Missing measurement value; review sensor/data feed."})
        avg = row["rolling_avg_watts_3"]
        if pd.notna(avg) and avg >= CRITICAL_AVG_WATTS:
            severity, threshold = "CRITICAL", f">={CRITICAL_AVG_WATTS:g} W rolling average"
        elif pd.notna(avg) and avg >= WARNING_AVG_WATTS:
            severity, threshold = "WARNING", f">={WARNING_AVG_WATTS:g} W rolling average"
        else:
            continue
        alert_rows.append({**base, "alert_type": "HIGH_POWER_ROLLING_AVERAGE", "severity": severity,
            "observed_value": round(float(avg), 2), "threshold": threshold,
            "rolling_avg_watts_3": round(float(avg), 2),
            "message": f"3-reading rolling average reached the {severity.lower()} demonstration threshold."})

    output_cols = REQUIRED_COLUMNS + ["rolling_avg_watts_3", "rolling_status"]
    if "quality_flag" in work.columns:
        output_cols.append("quality_flag")
    readings = work[output_cols].copy()
    alerts = pd.DataFrame(alert_rows, columns=["timestamp", "sensor_id", "alert_type", "severity", "observed_value", "threshold", "rolling_avg_watts_3", "message", "source_row"])
    return readings, alerts


def build_alerts(df: pd.DataFrame) -> pd.DataFrame:
    return analyze_readings(df)[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="input/task2-simulated-readings.csv")
    parser.add_argument("--output", default="output/alerts.csv")
    parser.add_argument("--rolling-output", default="output/rolling-averages.csv")
    args = parser.parse_args()
    df = pd.read_csv(args.input)
    readings, alerts = analyze_readings(df)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.rolling_output).parent.mkdir(parents=True, exist_ok=True)
    readings.to_csv(args.rolling_output, index=False)
    alerts.to_csv(args.output, index=False)
    print(f"Readings processed: {len(df)}")
    print(f"Rolling-average alerts: {(alerts.alert_type == 'HIGH_POWER_ROLLING_AVERAGE').sum()}")
    print(f"Data-quality alerts: {(alerts.alert_type == 'DATA_QUALITY_MISSING').sum()}")
    if len(alerts): print(alerts.groupby(["alert_type", "severity"]).size().to_string())
    print(f"Saved: {args.rolling_output}")
    print(f"Saved: {args.output}")

if __name__ == "__main__":
    main()
