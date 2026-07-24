"""
Middleware Module
FastAPI middleware for request/response processing
"""

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.gzip import GZipMiddleware

from ..config import get_settings


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    """Add correlation ID to requests for tracing"""
    
    async def dispatch(self, request: Request, call_next) -> Response:
        # Generate or use existing correlation ID
        correlation_id = request.headers.get("X-Correlation-ID", "")
        if not correlation_id:
            import uuid
            correlation_id = str(uuid.uuid4())
        
        # Add to request state
        request.state.correlation_id = correlation_id
        
        # Add to response headers
        response = await call_next(request)
        response.headers["X-Correlation-ID"] = correlation_id
        
        return response


class RequestIdMiddleware(BaseHTTPMiddleware):
    """Add unique request ID to each request"""
    
    async def dispatch(self, request: Request, call_next) -> Response:
        import uuid
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        
        return response


def get_cors_middleware(settings: dict) -> CORSMiddleware:
    """Configure CORS middleware"""
    return CORSMiddleware(
        allow_origins=settings.get("allow_origins", ["*"]),
        allow_credentials=settings.get("allow_credentials", True),
        allow_methods=settings.get("allow_methods", ["*"]),
        allow_headers=settings.get("allow_headers", ["*"]),
    )


def get_gzip_middleware() -> GZipMiddleware:
    """Configure GZip compression middleware"""
    return GZipMiddleware(
        minimum_size=1000,
        compresslevel=9,
    )
