"""
Structured Logging Configuration
JSON logging setup for LifeCore-AI
"""

import logging
import sys
from typing import Any, Dict, Optional
from datetime import datetime
import json

from ...config import get_settings


class JSONFormatter(logging.Formatter):
    """Custom formatter for JSON logging"""
    
    def __init__(self, include_timestamp: bool = True):
        super().__init__()
        self.include_timestamp = include_timestamp
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON"""
        log_data: Dict[str, Any] = {
            "level": record.levelname,
            "message": record.getMessage(),
            "logger": record.name,
        }
        
        if self.include_timestamp:
            log_data["timestamp"] = datetime.utcnow().isoformat() + "Z"
        
        # Add correlation ID if available
        if hasattr(record, "correlation_id"):
            log_data["correlation_id"] = record.correlation_id
        
        # Add request ID if available
        if hasattr(record, "request_id"):
            log_data["request_id"] = record.request_id
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = {
                "type": record.exc_info[0].__name__ if record.exc_info[0] else None,
                "message": str(record.exc_info[1]) if record.exc_info[1] else None,
                "traceback": self.formatException(record.exc_info)
            }
        
        # Add extra fields
        for key, value in record.__dict__.items():
            if key not in (
                "name", "msg", "args", "created", "filename", "funcName",
                "levelname", "levelno", "lineno", "module", "msecs",
                "pathname", "process", "processName", "relativeCreated",
                "stack_info", "exc_info", "exc_text", "thread", "threadName",
                "message", "asctime", "correlation_id", "request_id"
            ):
                try:
                    # Convert to JSON-serializable
                    if isinstance(value, (dict, list, str, int, float, bool, type(None))):
                        log_data[key] = value
                    else:
                        log_data[key] = str(value)
                except Exception:
                    log_data[key] = str(value)
        
        return json.dumps(log_data)


class StructuredLogger:
    """Structured logger with correlation ID support"""
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        
        # Remove existing handlers
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # Add console handler with JSON formatter
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(JSONFormatter())
        self.logger.addHandler(console_handler)
        
        # Propagate to root logger
        self.logger.propagate = False
    
    def _add_context(self, extra: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Add correlation ID and request ID to log context"""
        # Get from current request context if available
        from fastapi import Request
        import contextvars
        
        request_var: contextvars.ContextVar[Optional[Request]] = contextvars.ContextVar(
            "request", default=None
        )
        
        context = {}
        request = request_var.get()
        if request:
            if hasattr(request.state, "correlation_id"):
                context["correlation_id"] = request.state.correlation_id
            if hasattr(request.state, "request_id"):
                context["request_id"] = request.state.request_id
        
        if extra:
            context.update(extra)
        
        return context
    
    def debug(self, message: str, **kwargs):
        self.logger.debug(message, extra={**self._add_context(), **kwargs})
    
    def info(self, message: str, **kwargs):
        self.logger.info(message, extra={**self._add_context(), **kwargs})
    
    def warning(self, message: str, **kwargs):
        self.logger.warning(message, extra={**self._add_context(), **kwargs})
    
    def error(self, message: str, **kwargs):
        self.logger.error(message, extra={**self._add_context(), **kwargs})
    
    def exception(self, message: str, **kwargs):
        self.logger.exception(message, extra={**self._add_context(), **kwargs})


# Setup logging
def setup_logging():
    """Configure structured logging for the application"""
    settings = get_settings()
    
    # Set root logger level
    root_logger = logging.getLogger()
    root_logger.setLevel(
        getattr(logging, settings.log_level.upper(), logging.INFO)
    )
    
    # Remove existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Add JSON console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(JSONFormatter())
    root_logger.addHandler(console_handler)
    
    # Suppress noisy libraries
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("uvicorn").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)


# Create module-level logger
logger = StructuredLogger(__name__)
