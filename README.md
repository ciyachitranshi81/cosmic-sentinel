# COSMIC SENTINEL

COSMIC SENTINEL is a local system monitoring dashboard. It collects CPU, memory, and network activity, then uses rolling statistics to flag unusual readings.

## Features

- Live CPU, memory, upload, and download telemetry
- FastAPI backend with JSON endpoints
- C++ rolling statistics exposed to Python through pybind11
- Baseline-aware anomaly detection with warning and anomaly states
- CSV logging for warning and anomaly events

The detector collects 30 baseline readings before scoring a metric. Warnings begin at an absolute z-score of 2, and anomalies begin at 3. Network rates are normalized before scoring. The process monitor and activity log panels in the dashboard are placeholders at this stage.

## Requirements

- Python 3
- CMake 3.18 or newer
- A C and C++ compiler with C++17 support

On macOS, install Apple's command line tools and CMake if they are not already available.

```bash
xcode-select --install
brew install cmake
```

## Setup

Run these commands from the repository root.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install fastapi "uvicorn[standard]" psutil pybind11
cmake -S . -B build -DPython_EXECUTABLE="$(python -c 'import sys; print(sys.executable)')"
cmake --build build
```

## Start the dashboard

```bash
source .venv/bin/activate
uvicorn backend.main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in a browser. The Plotly chart and web font are loaded from public CDNs.

## API endpoints

| Endpoint | Description |
| --- | --- |
| `/health` | Backend health check |
| `/api/status` | Service status |
| `/api/telemetry` | Latest CPU, memory, and network readings |
| `/api/detection` | Latest anomaly detection results |
| `/api/monitoring` | Telemetry and detection results together |

The backend creates `logs/anomalies_v3.csv` when monitoring starts. It records warning and anomaly events.

## Project layout

- `backend/` contains the FastAPI app and monitoring service
- `frontend/` contains the dashboard HTML, styles, and JavaScript
- `src/python/` contains telemetry collection, detection, and process monitoring scripts
- `src/cpp/` contains the rolling statistics implementation and Python bindings

The anomaly simulator in `src/python/anomaly_simulator.py` prints synthetic scenarios to the terminal. It does not create system load or send data to the dashboard.
