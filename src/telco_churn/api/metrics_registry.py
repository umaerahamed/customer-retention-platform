import time
import psutil
from prometheus_client import Counter, Histogram, Gauge

# Application Metrics
REQUEST_COUNT = Counter(
    "api_requests_total",
    "Total count of HTTP requests",
    ["method", "endpoint", "status_code"]
)

REQUEST_LATENCY = Histogram(
    "api_request_duration_seconds",
    "HTTP request latency",
    ["method", "endpoint"]
)

PREDICTION_COUNT = Counter(
    "model_predictions_total",
    "Total predictions made",
    ["model_version", "risk_level"]
)

PREDICTION_PROBABILITY = Histogram(
    "model_prediction_probability",
    "Distribution of churn probabilities",
    ["model_version"],
    buckets=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
)

API_ERRORS = Counter(
    "api_errors_total",
    "Total count of API errors",
    ["endpoint", "error_type"]
)

# System Metrics
SYS_CPU = Gauge("system_cpu_usage_percent", "CPU usage percent")
SYS_RAM = Gauge("system_ram_usage_bytes", "RAM usage in bytes")
SYS_UPTIME = Gauge("system_uptime_seconds", "Process uptime in seconds")

_START_TIME = time.time()

def update_system_metrics():
    """Updates system-level metrics for Prometheus."""
    SYS_CPU.set(psutil.cpu_percent())
    SYS_RAM.set(psutil.virtual_memory().used)
    SYS_UPTIME.set(time.time() - _START_TIME)
