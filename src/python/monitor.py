
import sys
import csv
import math

from pathlib import Path
from datetime import datetime

# ==========================================
# PROJECT PATH AND C++ INTEGRATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(PROJECT_ROOT / "build"))

import cosmic_cpp

from telemetry_collector import collect_telemetry


# ==========================================
# CONFIGURATION
# ==========================================

WINDOW_SIZE = 30
MIN_BASELINE_READINGS = 30

LOG_DIR = PROJECT_ROOT / "logs"
LOG_FILE = LOG_DIR / "anomalies_v3.csv"

# Minimum standard deviation floors.
# Network values are in log1p space.

MIN_STD_DEV = {
    "CPU": 3.0,
    "Memory": 1.5,
    "Upload": 0.35,
    "Download": 0.35,
}


# ==========================================
# METRIC CONFIGURATION
# ==========================================

METRICS = {
    "CPU": ("cpu_percent", "%"),
    "Memory": ("memory_percent", "%"),
    "Upload": ("upload_bytes_per_sec", "bytes/sec"),
    "Download": ("download_bytes_per_sec", "bytes/sec"),
}


# ==========================================
# C++ ROLLING STATISTICS ENGINES
# ==========================================

engines = {
    metric: cosmic_cpp.RollingStatistics(WINDOW_SIZE)
    for metric in METRICS
}


# ==========================================
# STATISTICAL NORMALIZATION
# ==========================================

def transform_value(value, metric):

    # CPU and memory remain unchanged.
    if metric in ("CPU", "Memory"):
        return value

    # Network rates use logarithmic normalization.
    return math.log1p(max(0.0, value))


def get_statistic_scale(metric):

    if metric in ("Upload", "Download"):
        return "log1p(bytes/sec)"

    return "raw"


# ==========================================
# CSV LOGGING SETUP
# ==========================================

def setup_logging():

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    if not LOG_FILE.exists() or LOG_FILE.stat().st_size == 0:

        with open(LOG_FILE, "w", newline="") as file:

            writer = csv.writer(file)

            writer.writerow([
                "timestamp",
                "metric",
                "value",
                "unit",
                "z_score",
                "status",
                "baseline_mean_stat",
                "baseline_std_stat",
                "statistic_scale",
            ])


# ==========================================
# LOG ANOMALY EVENTS
# ==========================================

def log_event(
    timestamp,
    metric,
    value,
    unit,
    z_score,
    status,
    engine
):

    with open(LOG_FILE, "a", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([
            timestamp,
            metric,
            round(value, 2),
            unit,
            round(z_score, 2),
            status,
            round(engine.mean(), 4),
            round(engine.standard_deviation(), 4),
            get_statistic_scale(metric),
        ])


# ==========================================
# ANOMALY DETECTION
# ==========================================

def evaluate_reading(value, engine, metric):

    window = engine.get_window()

    # Collect sufficient historical readings first.
    if len(window) < MIN_BASELINE_READINGS:
        return None, "COLLECTING BASELINE"

    mean = engine.mean()

    std_dev = engine.standard_deviation()

    # Apply metric-specific minimum variability.
    effective_std = max(
        std_dev,
        MIN_STD_DEV[metric]
    )

    z_score = (value - mean) / effective_std

    if abs(z_score) >= 3:
        return z_score, "ANOMALY"

    if abs(z_score) >= 2:
        return z_score, "WARNING"

    return z_score, "NORMAL"


# ==========================================
# PROCESS EACH METRIC
# ==========================================


def process_metric(timestamp, metric, value, unit):

    engine = engines[metric]

    # Handle unavailable network readings.
    if value is None:
        return {
            "metric": metric,
            "value": None,
            "unit": unit,
            "z_score": None,
            "status": "INITIALIZING"
        }

    raw_value = float(value)

    # Transform network values before statistical analysis.
    statistical_value = transform_value(
        raw_value,
        metric
    )

    # Run the existing detection algorithm.
    z_score, status = evaluate_reading(
        statistical_value,
        engine,
        metric
    )

    # Log warnings and anomalies.
    if status in ("WARNING", "ANOMALY"):

        log_event(
            timestamp,
            metric,
            raw_value,
            unit,
            z_score,
            status,
            engine
        )

    # Preserve baseline protection.
    if status in ("COLLECTING BASELINE", "NORMAL"):
        engine.add_value(statistical_value)

    # Return detection results to the API.
    return {
        "metric": metric,
        "value": round(raw_value, 2),
        "unit": unit,
        "z_score": round(z_score, 2) if z_score is not None else None,
        "status": status
    }

# ==========================================
# CONTINUOUS MONITORING
# ==========================================

def monitor():

    setup_logging()

    print("\n====================================")
    print("          COSMIC SENTINEL")
    print("       CONTINUOUS MONITOR")
    print("====================================\n")

    print(f"Log file: {LOG_FILE}")

    print("Monitoring CPU, Memory and Network...")

    print("Press Ctrl + C to stop monitoring.\n")

    reading_count = 0

    try:

        while True:

            reading_count += 1

            telemetry = collect_telemetry()

            timestamp = datetime.now().astimezone().isoformat(
                timespec="seconds"
            )

            print("\n---------------------------------------------")
            print(f"Reading {reading_count}")
            print(f"Timestamp: {timestamp}")
            print("---------------------------------------------")

            for metric, (key, unit) in METRICS.items():

                value = telemetry[key]

                process_metric(
                    timestamp,
                    metric,
                    value,
                    unit
                )

            print("---------------------------------------------")

    except KeyboardInterrupt:

        print("\n\nMonitoring stopped by user.")

        print(f"Total readings: {reading_count}")

        print(f"Anomaly log: {LOG_FILE}")

        print("\nCOSMIC SENTINEL shutdown complete.")


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    monitor()
