
import sys
import threading
import time
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parents[1]

PYTHON_DIR = PROJECT_ROOT / "src" / "python"
sys.path.insert(0, str(PYTHON_DIR))

from telemetry_collector import collect_telemetry
import monitor as detection_engine


class MonitoringService:

    def __init__(self):
        self.latest_telemetry = {}
        self.latest_detection = {}
        self.running = False
        self.thread = None
        self.lock = threading.Lock()

    def start(self):
        if self.running:
            return

        self.running = True
        self.thread = threading.Thread(
            target=self._monitor_loop,
            daemon=True
        )
        self.thread.start()

    def _monitor_loop(self):
        detection_engine.setup_logging()

        while self.running:
            telemetry = collect_telemetry()

            timestamp = datetime.now().astimezone().isoformat(
                timespec="seconds"
            )

            detection_results = {}

            for metric, (key, unit) in detection_engine.METRICS.items():
                result = detection_engine.process_metric(
                    timestamp,
                    metric,
                    telemetry[key],
                    unit
                )
                detection_results[metric] = result

            with self.lock:
                self.latest_telemetry = telemetry.copy()
                self.latest_detection = detection_results

            time.sleep(1)

    def get_data(self):
        with self.lock:
            return {
                "telemetry": self.latest_telemetry.copy(),
                "detection": self.latest_detection.copy()
            }


monitoring_service = MonitoringService()
