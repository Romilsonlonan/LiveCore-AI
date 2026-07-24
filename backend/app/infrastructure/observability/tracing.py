"""
Distributed Tracing Configuration
OpenTelemetry tracing setup for LifeCore-AI
"""

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from opentelemetry.instrumentation.asyncpg import AsyncPGInstrumentor
from opentelemetry.trace import Status, StatusCode

from ...config import get_settings


# Initialize tracer provider
def setup_tracing() -> TracerProvider:
    """Setup OpenTelemetry tracing"""
    settings = get_settings()
    
    # Create resource with service name
    resource = Resource.create(
        attributes={
            "service.name": "lifecore-backend",
            "service.version": settings.app_version,
            "environment": settings.environment,
        }
    )
    
    # Create tracer provider
    tracer_provider = TracerProvider(resource=resource)
    
    # Configure exporters based on environment
    if settings.otel_enabled:
        # Production: Export to OTLP (Jaeger, Zipkin, etc.)
        span_exporter = OTLPSpanExporter(
            endpoint=settings.otel_exporter_otlp_endpoint,
            insecure=True  # For development, use False in production with TLS
        )
    else:
        # Development: Export to console
        span_exporter = ConsoleSpanExporter()
    
    # Add span processor
    span_processor = BatchSpanProcessor(span_exporter)
    tracer_provider.add_span_processor(span_processor)
    
    # Set as global tracer provider
    trace.set_tracer_provider(tracer_provider)
    
    return tracer_provider


# Get tracer
def get_tracer() -> trace.Tracer:
    """Get a tracer for the current module"""
    return trace.get_tracer(__name__)


# Instrument FastAPI
def instrument_fastapi(app):
    """Instrument FastAPI application with OpenTelemetry"""
    FastAPIInstrumentor.instrument_app(app)


# Instrument SQLAlchemy
def instrument_sqlalchemy():
    """Instrument SQLAlchemy with OpenTelemetry"""
    SQLAlchemyInstrumentor().instrument()
    AsyncPGInstrumentor().instrument()


# Context manager for spans
def trace_function(function_name: str):
    """Decorator to trace a function"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            tracer = get_tracer()
            with tracer.start_as_current_span(function_name) as span:
                try:
                    result = func(*args, **kwargs)
                    span.set_status(Status(StatusCode.OK))
                    return result
                except Exception as e:
                    span.record_exception(e)
                    span.set_status(Status(StatusCode.ERROR, description=str(e)))
                    raise
        return wrapper
    return decorator


# Async context manager for spans
async def trace_async_function(function_name: str):
    """Decorator to trace an async function"""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            tracer = get_tracer()
            with tracer.start_as_current_span(function_name) as span:
                try:
                    result = await func(*args, **kwargs)
                    span.set_status(Status(StatusCode.OK))
                    return result
                except Exception as e:
                    span.record_exception(e)
                    span.set_status(Status(StatusCode.ERROR, description=str(e)))
                    raise
        return wrapper
    return decorator
