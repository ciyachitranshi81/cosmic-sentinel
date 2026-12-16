
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(PROJECT_ROOT / "build"))

from anomaly_simulator import generate_scenario


def test_all_scenarios():

    scenarios = ["cpu", "memory", "upload", "download"]

    for scenario in scenarios:

        readings = generate_scenario(scenario)

        assert len(readings) == 18

        # First 10 readings should be baseline
        for reading in readings[:10]:
            assert reading["cpu_percent"] == 15.0

        # Last 5 readings should return to baseline
        for reading in readings[-5:]:
            assert reading["memory_percent"] == 60.0

        print(f"{scenario.upper()} simulator: PASSED")


def test_invalid_scenario():

    try:
        generate_scenario("invalid")
    except ValueError:
        print("Invalid scenario validation: PASSED")
    else:
        raise AssertionError("Invalid scenario was accepted")


if __name__ == "__main__":

    test_all_scenarios()
    test_invalid_scenario()

    print("\nAll simulator tests passed!")
