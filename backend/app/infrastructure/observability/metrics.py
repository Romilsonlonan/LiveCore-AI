"""
Metrics Configuration
OpenTelemetry metrics setup for LifeCore-AI
"""

from opentelemetry import metrics
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import ConsoleMetricsExporter, PeriodicExportingMetricReader
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.sdk.resources import Resource
from prometheus_client import start_http_server, Counter, Histogram, Gauge

from ...config import get_settings


# Prometheus metrics (for /metrics endpoint)
class PrometheusMetrics:
    """Prometheus metrics for LifeCore-AI"""
    
    def __init__(self, port: int = 8000):
        # Start HTTP server for Prometheus
        start_http_server(port + 1)  # Run on port 8001
        
        # Request counter
        self.request_count = Counter(
            'lifecore_requests_total',
            'Total number of requests',
            ['method', 'endpoint', 'status_code']
        )
        
        # Request latency
        self.request_latency = Histogram(
            'lifecore_request_latency_seconds',
            'Request latency in seconds',
            ['method', 'endpoint']
        )
        
        # Active requests
        self.active_requests = Gauge(
            'lifecore_active_requests',
            'Number of active requests'
        )
        
        # Error counter
        self.error_count = Counter(
            'lifecore_errors_total',
            'Total number of errors',
            ['error_type', 'endpoint']
        )
        
        # Database query metrics
        self.db_query_count = Counter(
            'lifecore_db_queries_total',
            'Total number of database queries',
            ['query_type', 'table']
        )
        
        self.db_query_latency = Histogram(
            'lifecore_db_query_latency_seconds',
            'Database query latency in seconds',
            ['query_type']
        )


# Initialize Prometheus metrics
prometheus_metrics = PrometheusMetrics()


# OpenTelemetry metrics setup
def setup_metrics() -> MeterProvider:
    """Setup OpenTelemetry metrics"""
    settings = get_settings()
    
    # Create resource
    resource = Resource.create(
        attributes={
            "service.name": "lifecore-backend",
            "service.version": settings.app_version,
            "environment": settings.environment,
        }
    )
    
    # Create meter provider
    meter_provider = MeterProvider(resource=resource)
    
    # Configure exporters
    if settings.otel_enabled:
        # Production: Export to OTLP (Prometheus, etc.)
        metric_exporter = OTLPMetricExporter(
            endpoint=settings.otel_exporter_otlp_endpoint,
            insecure=True
        )
    else:
        # Development: Export to console
        metric_exporter = ConsoleMetricsExporter()
    
    # Add metric reader
    metric_reader = PeriodicExportingMetricReader(metric_exporter)
    meter_provider.add_metric_reader(metric_reader)
    
    # Set as global meter provider
    metrics.set_meter_provider(meter_provider)
    
    return meter_provider


# Get meter
def get_meter() -> metrics.Meter:
    """Get a meter for the current module"""
    return metrics.get_meter(__name__)


# Create custom metrics
def create_custom_metrics():
    """Create custom OpenTelemetry metrics"""
    meter = get_meter()
    
    # Request counter
    request_counter = meter.create_counter(
        "http.requests.count",
        description="Number of HTTP requests"
    )
    
    # Request latency
    request_latency = meter.create_histogram(
        "http.requests.latency",
        description="HTTP request latency in milliseconds",
        unit="ms"
    )
    
    # Error counter
    error_counter = meter.create_counter(
        "http.errors.count",
        description="Number of HTTP errors"
    )
    
    # Active requests gauge
    active_requests = meter.create_up_down_counter(
        "http.active_requests",
        description="Number of active HTTP requests"
    )
    
    return {
        "request_counter": request_counter,
        "request_latency": request_latency,
        "error_counter": error_counter,
        "active_requests": active_requests,
    }
