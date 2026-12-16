
import psutil
from datetime import datetime


def collect_processes():

    processes = []

    for process in psutil.process_iter(
        ["pid", "name", "username", "memory_percent"]
    ):

        try:
            info = process.info

            cpu_usage = process.cpu_percent(interval=None)

            connections = len(process.net_connections())

            processes.append({
                "pid": info["pid"],
                "name": info["name"] or "Unknown",
                "username": info["username"] or "Unknown",
                "cpu_percent": cpu_usage,
                "memory_percent": info["memory_percent"] or 0.0,
                "connections": connections
            })

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):
            continue

    return processes


def display_processes(processes):

    print("\n" + "=" * 90)
    print("          COSMIC SENTINEL - PROCESS MONITOR")
    print("=" * 90)

    print(
        f"{'PID':<10}"
        f"{'PROCESS':<25}"
        f"{'CPU %':<12}"
        f"{'MEMORY %':<14}"
        f"{'CONNECTIONS':<15}"
    )

    print("-" * 90)

    for process in sorted(
        processes,
        key=lambda p: p["cpu_percent"],
        reverse=True
    )[:15]:

        print(
            f"{process['pid']:<10}"
            f"{process['name'][:23]:<25}"
            f"{process['cpu_percent']:<12.2f}"
            f"{process['memory_percent']:<14.2f}"
            f"{process['connections']:<15}"
        )


if __name__ == "__main__":

    print("Collecting running process information...")

    # Prime CPU counters before measuring.
    for process in psutil.process_iter():
        try:
            process.cpu_percent(interval=None)
        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied
        ):
            pass

    import time
    time.sleep(1)

    process_data = collect_processes()

    display_processes(process_data)

    print("\nCollection time:", datetime.now().astimezone())
    print("Total processes collected:", len(process_data))
