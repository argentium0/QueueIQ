import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .database import init_db
from .metrics import HTTP_REQUESTS_TOTAL, HTTP_REQUEST_DURATION_SECONDS
from .routers import auth, tickets, counters, services, analytics, health

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Virtual Queue Management and Service Analytics System for University Service Counters",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def prometheus_metrics_middleware(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration = time.time() - start_time
    
    endpoint = request.url.path
    # Group dynamic endpoints for metrics
    if endpoint.startswith("/tickets/") and not (endpoint.endswith("/complete") or endpoint.endswith("/skip")):
        metric_endpoint = "/tickets/{ref}"
    elif endpoint.startswith("/counters/") and endpoint.endswith("/next"):
        metric_endpoint = "/counters/{id}/next"
    elif endpoint.startswith("/counters/"):
        metric_endpoint = "/counters/{id}"
    elif endpoint.startswith("/tickets/") and (endpoint.endswith("/complete") or endpoint.endswith("/skip")):
        metric_endpoint = "/tickets/{id}/action"
    else:
        metric_endpoint = endpoint

    HTTP_REQUESTS_TOTAL.labels(
        method=request.method, 
        endpoint=metric_endpoint, 
        status=response.status_code
    ).inc()
    
    HTTP_REQUEST_DURATION_SECONDS.labels(
        method=request.method, 
        endpoint=metric_endpoint
    ).observe(duration)
    
    return response

# Include routers
app.include_router(auth.router)
app.include_router(tickets.router)
app.include_router(counters.router)
app.include_router(services.router)
app.include_router(analytics.router)
app.include_router(health.router)

@app.get("/")
def root():
    return {
        "app": "QueueIQ API",
        "docs": "/docs",
        "health": "/health",
        "metrics": "/metrics"
    }
