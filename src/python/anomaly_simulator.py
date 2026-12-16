
"""
COSMIC SENTINEL
Controlled Anomaly Simulator

Generates synthetic telemetry readings.
Does not create actual system load.
"""

import time


BASELINE = {
    "cpu_percent": 15.0,
    "memory_percent": 60.0,
    "upload_bytes_per_sec": 50000.0,
    "download_bytes_per_sec": 200000.0,
}

ANOMALIES = {
    "cpu": {
        "cpu_percent": 95.0,
    },
    "memory": {
        "memory_percent": 95.0,
    },
    "upload": {
        "upload_bytes_per_sec": 5000000.0,
    },
    "download": {
        "download_bytes_per_sec": 10000000.0,
    },
}


def generate_scenario(metric="cpu"):

    if metric not in ANOMALIES:
        raise ValueError(
            "Choose cpu, memory, upload or download"
        )

    readings = []

    # Establish normal baseline
    for _ in range(10):
        readings.append(BASELINE.copy())

    # Inject controlled anomaly
    for _ in range(3):
        reading = BASELINE.copy()
        reading.update(ANOMALIES[metric])
        readings.append(reading)

    # Return to normal
    for _ in range(5):
        readings.append(BASELINE.copy())

    return readings


def run_simulation(metric="cpu", interval=0.5):

    readings = generate_scenario(metric)

    print("\n===================================")
    print("       COSMIC SENTINEL")
    print("        ANOMALY SIMULATOR")
    print("===================================")

    print(f"Scenario: {metric.upper()}")

    for index, reading in enumerate(readings, start=1):

        print(f"\nReading {index}/{len(readings)}")

        for name, value in reading.items():
            print(f"{name}: {value}")

        if index <= 10:
            print("Expected state: NORMAL BASELINE")
        elif index <= 13:
            print("Expected state: INJECTED ANOMALY")
        else:
            print("Expected state: RECOVERY")

        time.sleep(interval)

    print("\nSimulation completed.")


if __name__ == "__main__":

    print("\nAvailable scenarios:")
    print("1. CPU")
    print("2. Memory")
    print("3. Upload")
    print("4. Download")

    choice = input("\nSelect scenario (1-4): ").strip()

    scenarios = {
        "1": "cpu",
        "2": "memory",
        "3": "upload",
        "4": "download",
    }

    if choice not in scenarios:
        print("Invalid selection.")
    else:
        run_simulation(scenarios[choice])
