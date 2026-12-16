
import time
import psutil


# ==========================================
# NETWORK RATE TRACKER
# ==========================================

class NetworkRateTracker:

    def __init__(self):
        self.previous_sent = None
        self.previous_received = None
        self.previous_time = None

    def get_rates(self):

        network = psutil.net_io_counters()
        current_time = time.monotonic()

        # Initialize first reading
        if self.previous_time is None:

            self.previous_sent = network.bytes_sent
            self.previous_received = network.bytes_recv
            self.previous_time = current_time

            return None, None

        elapsed = current_time - self.previous_time

        if elapsed <= 0:
            return None, None

        sent_difference = max(
            0,
            network.bytes_sent - self.previous_sent
        )

        received_difference = max(
            0,
            network.bytes_recv - self.previous_received
        )

        upload_rate = sent_difference / elapsed
        download_rate = received_difference / elapsed

        # Update previous counters
        self.previous_sent = network.bytes_sent
        self.previous_received = network.bytes_recv
        self.previous_time = current_time

        return upload_rate, download_rate


# ==========================================
# NETWORK TRACKER INSTANCE
# ==========================================

network_tracker = NetworkRateTracker()


# ==========================================
# SYSTEM TELEMETRY COLLECTOR
# ==========================================

def collect_telemetry():

    cpu = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()

    upload, download = network_tracker.get_rates()

    return {
        "timestamp": time.time(),
        "cpu_percent": cpu,
        "memory_percent": memory.percent,
        "upload_bytes_per_sec": upload,
        "download_bytes_per_sec": download,
    }
