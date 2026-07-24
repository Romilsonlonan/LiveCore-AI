"""
API Response Schemas
Standard response schemas for the API
"""

from pydantic import BaseModel, Field
from typing import Generic, TypeVar, Optional, Any
from datetime import datetime

T = TypeVar('T')


class BaseResponse(BaseModel):
    """Base response schema with common fields"""
    success: bool = True
    message: Optional[str] = None
    correlation_id: Optional[str] = Field(None, description="Correlation ID for tracing")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ErrorResponse(BaseResponse):
    """Error response schema"""
    success: bool = False
    error: dict = Field(..., description="Error details")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": False,
                "error": {
                    "code": "E00_INTERNAL_ERROR",
                    "message": "Erro interno do servidor",
                    "details": {}
                },
                "correlation_id": "abc-123-def-456",
                "timestamp": "2024-01-01T00:00:00Z"
            }
        }


class PaginatedResponse(BaseResponse, Generic[T]):
    """Paginated response schema"""
    data: list[T] = Field(default_factory=list)
    pagination: dict = Field(
        default_factory=dict,
        description="Pagination metadata"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "data": [],
                "pagination": {
                    "total": 0,
                    "page": 1,
                    "limit": 10,
                    "total_pages": 0
                },
                "timestamp": "2024-01-01T00:00:00Z"
            }
        }


class HealthResponse(BaseResponse):
    """Health check response schema"""
    service: str = "LifeCore-AI Backend"
    version: str = "0.1.0"
    environment: str = "development"
    dependencies: dict = Field(default_factory=dict)
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "service": "LifeCore-AI Backend",
                "version": "0.1.0",
                "environment": "development",
                "dependencies": {
                    "database": "healthy",
                    "redis": "healthy",
                    "rabbitmq": "healthy"
                },
                "timestamp": "2024-01-01T00:00:00Z"
            }
        }
