
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "build"))

import cosmic_cpp

WINDOW_SIZE = 10
MIN_BASELINE_READINGS = 5


def evaluate_reading(value, engine):

    window = engine.get_window()

    if len(window) < MIN_BASELINE_READINGS:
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


engine = cosmic_cpp.RollingStatistics(WINDOW_SIZE)

# Five identical historical readings.
for _ in range(5):
    engine.add_value(50.0)

print("Test 1: Same reading")
print(evaluate_reading(50.0, engine))

print("\nTest 2: Different reading")
print(evaluate_reading(60.0, engine))
