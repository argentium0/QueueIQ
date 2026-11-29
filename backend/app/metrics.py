from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST

HTTP_REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Total HTTP requests received",
    ["method", "endpoint", "status"]
)

HTTP_REQUEST_DURATION_SECONDS = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "endpoint"],
    buckets=[0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0]
)

WAITING_TICKETS_GAUGE = Gauge(
    "queueiq_waiting_tickets",
    "Current number of waiting tickets in queue",
    ["service_name"]
)

ACTIVE_COUNTERS_GAUGE = Gauge(
    "queueiq_active_counters",
    "Current number of open/active counters"
)

COMPLETED_TICKETS_TOTAL = Counter(
    "queueiq_completed_tickets_total",
    "Total number of completed tickets",
    ["service_name"]
)
