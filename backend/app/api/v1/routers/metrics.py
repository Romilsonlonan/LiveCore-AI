"""
Metrics Router
API endpoints for monitoring and metrics
"""

from fastapi import APIRouter, Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

# Create router
router = APIRouter(prefix="/metrics", tags=["monitoring"])


@router.get(
    "/",
    summary="Prometheus metrics",
    description="Prometheus metrics endpoint for monitoring",
    response_class=Response
)
async def get_metrics():
    """Get Prometheus metrics"""
    metrics_data = generate_latest()
    return Response(
        content=metrics_data,
        media_type=CONTENT_TYPE_LATEST
    )


@router.get(
    "/health",
    summary="Health check with metrics",
    description="Health check endpoint with detailed metrics"
)
async def health_with_metrics():
    """Health check with metrics"""
    return {
        "status": "healthy",
        "service": "LifeCore-AI Backend",
        "metrics": {
            "prometheus": "/api/v1/metrics/",
            "opentelemetry": "/api/v1/metrics/otel"  # TODO: Add OTLP metrics endpoint
        }
    }
