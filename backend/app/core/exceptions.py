"""
Exception Handling Module
Custom exceptions and global exception handlers
"""

from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from typing import Optional


class LifeCoreException(Exception):
    """Base exception for LifeCore-AI application"""
    
    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        error_code: str = "E00_INTERNAL_ERROR",
        details: Optional[dict] = None
    ):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)


class NotFoundException(LifeCoreException):
    """Resource not found exception"""
    
    def __init__(self, resource: str, identifier: str):
        super().__init__(
            message=f"{resource} não encontrado com identificador: {identifier}",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="E01_NOT_FOUND"
        )


class ValidationException(LifeCoreException):
    """Validation exception"""
    
    def __init__(self, message: str, details: Optional[dict] = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            error_code="E02_VALIDATION_ERROR",
            details=details
        )


class AuthenticationException(LifeCoreException):
    """Authentication exception"""
    
    def __init__(self, message: str = "Autenticação falhou"):
        super().__init__(
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="E03_AUTH_ERROR"
        )


class AuthorizationException(LifeCoreException):
    """Authorization exception"""
    
    def __init__(self, message: str = "Não autorizado"):
        super().__init__(
            message=message,
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="E04_AUTHZ_ERROR"
        )


class ConflictException(LifeCoreException):
    """Conflict exception (resource already exists)"""
    
    def __init__(self, message: str):
        super().__init__(
            message=message,
            status_code=status.HTTP_409_CONFLICT,
            error_code="E05_CONFLICT"
        )


class RateLimitException(LifeCoreException):
    """Rate limit exceeded exception"""
    
    def __init__(self, retry_after: int = 60):
        super().__init__(
            message=f"Limite de requisições excedido. Tente novamente em {retry_after} segundos.",
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            error_code="E06_RATE_LIMIT",
            details={"retry_after": retry_after}
        )


# Global exception handlers
def setup_exception_handlers(app):
    """Register global exception handlers"""
    
    @app.exception_handler(LifeCoreException)
    async def lifecore_exception_handler(request: Request, exc: LifeCoreException):
        return JSONResponse(
            status_code=exc.status_code,
            content=jsonable_encoder({
                "success": False,
                "error": {
                    "code": exc.error_code,
                    "message": exc.message,
                    "details": exc.details
                },
                "correlation_id": getattr(request.state, "correlation_id", None)
            })
        )
    
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=jsonable_encoder({
                "success": False,
                "error": {
                    "code": "E02_VALIDATION_ERROR",
                    "message": "Erro de validação",
                    "details": exc.errors()
                },
                "correlation_id": getattr(request.state, "correlation_id", None)
            })
        )
    
    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        # Log the error (in production, use proper logging)
        import traceback
        traceback.print_exc()
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=jsonable_encoder({
                "success": False,
                "error": {
                    "code": "E00_INTERNAL_ERROR",
                    "message": "Erro interno do servidor",
                    "details": str(exc) if get_settings().debug else {}
                },
                "correlation_id": getattr(request.state, "correlation_id", None)
            })
        )
