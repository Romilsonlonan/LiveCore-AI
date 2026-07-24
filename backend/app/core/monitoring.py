"""
Monitoring Middleware
Request monitoring and metrics collection
"""

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Callable, Awaitable
import time

from ..infrastructure.observability.logging import logger
from ..infrastructure.observability import prometheus_metrics


class MonitoringMiddleware(BaseHTTPMiddleware):
    """Middleware for monitoring requests and collecting metrics"""
    
    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        # Start timer
        start_time = time.time()
        
        # Increment active requests
        prometheus_metrics.active_requests.inc()
        
        # Log request start
        logger.info(
            "Request started",
            method=request.method,
            path=str(request.url.path),
            query_params=dict(request.query_params),
            client=request.client.host if request.client else None
        )
        
        try:
            # Process request
            response = await call_next(request)
            
            # Calculate latency
            latency = time.time() - start_time
            
            # Record metrics
            prometheus_metrics.request_count.labels(
                method=request.method,
                endpoint=str(request.url.path),
                status_code=str(response.status_code)
            ).inc()
            
            prometheus_metrics.request_latency.labels(
                method=request.method,
                endpoint=str(request.url.path)
            ).observe(latency)
            
            # Log request completion
            logger.info(
                "Request completed",
                method=request.method,
                path=str(request.url.path),
                status_code=response.status_code,
                latency_seconds=round(latency, 4)
            )
            
            return response
            
        except Exception as e:
            # Calculate latency
            latency = time.time() - start_time
            
            # Record error metrics
            prometheus_metrics.request_count.labels(
                method=request.method,
                endpoint=str(request.url.path),
                status_code="500"
            ).inc()
            
            prometheus_metrics.error_count.labels(
                error_type=type(e).__name__,
                endpoint=str(request.url.path)
            ).inc()
            
            # Log error
            logger.exception(
                "Request failed",
                method=request.method,
                path=str(request.url.path),
                error=str(e),
                latency_seconds=round(latency, 4)
            )
            
            raise
            
        finally:
            # Decrement active requests
            prometheus_metrics.active_requests.dec()


class DatabaseMonitoringMiddleware(BaseHTTPMiddleware):
    """Middleware for monitoring database queries"""
    
    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        response = await call_next(request)
        return response
