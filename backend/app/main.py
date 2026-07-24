from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from .config import get_settings
from .core.middleware import (
    CorrelationIdMiddleware,
    RequestIdMiddleware,
    get_cors_middleware,
    get_gzip_middleware,
)
from .core.monitoring import MonitoringMiddleware
from .core.exceptions import setup_exception_handlers, RateLimitException
from .infrastructure.observability.tracing import (
    setup_tracing,
    instrument_fastapi,
    instrument_sqlalchemy,
)
from .infrastructure.observability.logging import setup_logging
from .api.v1.routers import users, auth, health, agents, tasks, metrics

# Get settings
settings = get_settings()

# Rate limiter configuration
limiter = Limiter(key_func=get_remote_address)

# Setup observability
setup_logging()
setup_tracing()
instrument_sqlalchemy()

# Create FastAPI app
app = FastAPI(
    title="LifeCore-AI Backend API",
    description="Backend microservice for LifeCore-AI platform",
    version="0.1.0",
    docs_url="/api/v1/docs",
    redoc_url="/api/v1/redoc",
    openapi_url="/api/v1/openapi.json",
)

# Instrument FastAPI with OpenTelemetry
instrument_fastapi(app)

# Setup exception handlers
setup_exception_handlers(app)

# Rate limit exceeded handler
@app.exception_handler(RateLimitExceeded)
async def rate_limit_exceeded_handler(request: Request, exc: RateLimitExceeded):
    raise RateLimitException(retry_after=int(exc.detail.headers["Retry-After"]))

# Add middleware
app.add_middleware(CorrelationIdMiddleware)
app.add_middleware(RequestIdMiddleware)
app.add_middleware(MonitoringMiddleware)
app.add_middleware(get_cors_middleware({
    "allow_origins": ["*"],
    "allow_credentials": True,
    "allow_methods": ["*"],
    "allow_headers": ["*"],
}))
app.add_middleware(get_gzip_middleware())

# Include API routers
api_v1 = FastAPI(
    title="LifeCore-AI API v1",
    description="Version 1 of the LifeCore-AI API",
    version="0.1.0",
    prefix="/api/v1",
)

# Include domain routers
api_v1.include_router(health.router)
api_v1.include_router(users.router)
api_v1.include_router(auth.router)
api_v1.include_router(agents.router)
api_v1.include_router(tasks.router)
api_v1.include_router(metrics.router)
api_v1.include_router(agents.router)
api_v1.include_router(tasks.router)

# Mount API v1
app.mount("/api/v1", api_v1)


@app.get("/")
async def read_root():
    return {
        "status": "online",
        "service": "LifeCore-AI Backend",
        "version": "0.1.0",
        "docs": "/api/v1/docs"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}


# Lifespan events
from contextlib import asynccontextmanager
from .infrastructure.database.session import init_db, close_db

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await init_db()
    yield
    # Shutdown
    await close_db()

app.router.lifespan_context = lifespan
