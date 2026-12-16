
import sys
import csv
import time
from pathlib import Path
from datetime import datetime

import psutil

# ==========================================
# PROJECT SETUP
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "build"))

import cosmic_cpp


# ==========================================
# CONFIGURATION
# ==========================================

WINDOW_SIZE = 10
MIN_BASELINE_READINGS = 5
MONITOR_INTERVAL = 1

LOG_DIR = PROJECT_ROOT / "logs"
LOG_FILE = LOG_DIR / "process_anomalies.csv"

# Each process gets independent CPU and memory engines.
process_engines = {}


# ==========================================
# CSV LOGGING
# ==========================================

def setup_logging():

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    if not LOG_FILE.exists():
        with open(LOG_FILE, "w", newline="") as file:
            writer = csv.writer(file)

            writer.writerow([
                "timestamp",
                "pid",
                "process",
                "metric",
                "value",
                "z_score",
                "status",
                "baseline_mean",
                "baseline_std"
            ])


def log_event(timestamp, pid, name, metric,
              value, z_score, status, engine):

    with open(LOG_FILE, "a", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            timestamp,
            pid,
            name,
            metric,
            f"{value:.2f}",
            f"{z_score:.2f}" if z_score is not None else "N/A",
            status,
            f"{engine.mean():.2f}",
            f"{engine.standard_deviation():.2f}"
        ])


# ==========================================
# PROCESS ENGINE MANAGEMENT
# ==========================================

def get_process_engines(pid, create_time):

    identity = (pid, create_time)

    if identity not in process_engines:

        process_engines[identity] = {
            "CPU": cosmic_cpp.RollingStatistics(WINDOW_SIZE),
            "Memory": cosmic_cpp.RollingStatistics(WINDOW_SIZE)
        }

    return process_engines[identity]


# ==========================================
# ANOMALY DETECTION
# ==========================================

def evaluate_reading(value, engine):

    if len(engine.get_window()) < MIN_BASELINE_READINGS:
        return None, "COLLECTING BASELINE"

    mean = engine.mean()
    std_dev = engine.standard_deviation()

    if std_dev < 1e-9:

        if abs(value - mean) < 1e-9:
            return 0.0, "NORMAL"

        return None, "ZERO_VARIANCE_CHANGE"

    z_score = (value - mean) / std_dev

    if abs(z_score) >= 3:
        return z_score, "ANOMALY"

    if abs(z_score) >= 2:
        return z_score, "WARNING"

    return z_score, "NORMAL"


# ==========================================
# PROCESS COLLECTION
# ==========================================

def collect_processes():

    current_processes = {}

    for process in psutil.process_iter(
        ["pid", "name", "memory_percent", "create_time"]
    ):

        try:
            info = process.info

            pid = info["pid"]
            name = info["name"] or "Unknown"
            create_time = info["create_time"]

            cpu = process.cpu_percent(interval=None)
            memory = info["memory_percent"] or 0.0

            current_processes[(pid, create_time)] = {
                "pid": pid,
                "name": name,
                "create_time": create_time,
                "cpu": cpu,
                "memory": memory
            }

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):
            continue

    return current_processes


# ==========================================
# PROCESS ANALYSIS
# ==========================================

def analyze_process(timestamp, process_data):

    pid = process_data["pid"]
    name = process_data["name"]

    engines = get_process_engines(
        pid,
        process_data["create_time"]
    )

    for metric in ("CPU", "Memory"):

        value = process_data[metric.lower()]
        engine = engines[metric]

        z_score, status = evaluate_reading(value, engine)

        if status in (
            "WARNING",
            "ANOMALY",
            "ZERO_VARIANCE_CHANGE"
        ):

            log_event(
                timestamp,
                pid,
                name,
                metric,
                value,
                z_score,
                status,
                engine
            )

            if z_score is not None:
                print(
                    f"ALERT | PID: {pid} | {name} | "
                    f"{metric}: {value:.2f}% | "
                    f"Z-score: {z_score:.2f} | "
                    f"Status: {status}"
                )
            else:
                print(
                    f"ALERT | PID: {pid} | {name} | "
                    f"{metric}: {value:.2f}% | "
                    f"Status: {status}"
                )

        # Add current reading after evaluating it.
        engine.add_value(value)


# ==========================================
# CONTINUOUS MONITORING
# ==========================================

def monitor():

    setup_logging()

    print("\n========================================")
    print("       COSMIC SENTINEL")
    print("    PROCESS ANOMALY DETECTOR")
    print("========================================")

    print(f"\nLog file: {LOG_FILE}")
    print("Monitoring process CPU and memory...")
    print("Press Ctrl + C to stop.\n")

    # Prime CPU counters before monitoring.
    for process in psutil.process_iter():
        try:
            process.cpu_percent(interval=None)
        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):
            pass

    time.sleep(MONITOR_INTERVAL)

    iteration = 0

    try:

        while True:

            iteration += 1

            timestamp = datetime.now().astimezone().isoformat(
                timespec="seconds"
            )

            processes = collect_processes()

            print(
                f"\nReading {iteration} | "
                f"Processes: {len(processes)}"
            )

            for process_data in processes.values():
                analyze_process(timestamp, process_data)

            print("-" * 65)

            time.sleep(MONITOR_INTERVAL)

    except KeyboardInterrupt:

        print("\nMonitoring stopped.")

        print(f"Total readings: {iteration}")
        print(f"Process identities tracked: {len(process_engines)}")
        print(f"Log saved: {LOG_FILE}")


# ==========================================
# ENTRY POINT
# ==========================================

if __name__ == "__main__":
    monitor()
