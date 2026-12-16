
const API_URL = "/api/telemetry";

const history = {
    time: [],
    cpu: [],
    memory: []
};

function formatSpeed(bytes) {
    if (bytes === null || bytes === undefined) {
        return "--";
    }

    if (bytes < 1024) {
        return bytes.toFixed(1) + " B/s";
    }

    if (bytes < 1024 * 1024) {
        return (bytes / 1024).toFixed(2) + " KB/s";
    }

    return (bytes / (1024 * 1024)).toFixed(2) + " MB/s";
}

function updateValue(id, value) {
    document.getElementById(id).textContent = value;
}

function updateChart() {
    const chart = document.getElementById("telemetry-chart");

    const data = [
        {
            x: history.time,
            y: history.cpu,
            name: "CPU",
            type: "scatter",
            mode: "lines",
            line: { color: "#A78BFA", width: 3 }
        },
        {
            x: history.time,
            y: history.memory,
            name: "Memory",
            type: "scatter",
            mode: "lines",
            line: { color: "#55D6A1", width: 3 }
        }
    ];

    const layout = {
        paper_bgcolor: "#15151f",
        plot_bgcolor: "#15151f",
        font: { color: "#aaa6bd" },
        margin: { t: 20, r: 20, b: 45, l: 45 },
        xaxis: {
            title: "Time",
            gridcolor: "#282637"
        },
        yaxis: {
            title: "Usage (%)",
            gridcolor: "#282637",
            range: [0, 100]
        },
        legend: {
            orientation: "h",
            y: 1.15
        }
    };

    Plotly.react(chart, data, layout, {
        responsive: true,
        displayModeBar: false
    });
}

async function fetchTelemetry() {
    try {
        const response = await fetch(API_URL);

        if (!response.ok) {
            throw new Error("API request failed");
        }

        const data = await response.json();

        updateValue("cpu-value", data.cpu_percent.toFixed(1) + "%");
        updateValue("memory-value", data.memory_percent.toFixed(1) + "%");

        updateValue(
            "upload-value",
            formatSpeed(data.upload_bytes_per_sec)
        );

        updateValue(
            "download-value",
            formatSpeed(data.download_bytes_per_sec)
        );

        const now = new Date().toLocaleTimeString();

        history.time.push(now);
        history.cpu.push(data.cpu_percent);
        history.memory.push(data.memory_percent);

        // Keep the latest 20 readings
        if (history.time.length > 20) {
            history.time.shift();
            history.cpu.shift();
            history.memory.shift();
        }

        updateChart();

        document.getElementById("anomaly-status").textContent =
            "Telemetry connected. Anomaly detection integration pending.";

    } catch (error) {
        console.error("Telemetry error:", error);

        document.getElementById("anomaly-status").textContent =
            "Backend connection unavailable. Check the API server.";
    }
}

// Fetch immediately, then every 2 seconds
fetchTelemetry();
setInterval(fetchTelemetry, 2000);
