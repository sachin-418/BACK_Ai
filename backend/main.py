"""
FastAPI application entry point.

Why this file exists:
    Creates the FastAPI app, registers routers, configures middleware,
    and handles startup/shutdown events.

Input: None (started via `uvicorn backend.main:app` from PROJECT ROOT)
Output: Running FastAPI application

IMPORTANT: Run from the project root directory, NOT from inside backend/:
    uvicorn backend.main:app --reload
"""
import sys
from pathlib import Path

# Add project root to Python path (handles running from any directory)
PROJECT_ROOT = Path(__file__).parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from backend.api.routes import assessment, voice, image, report, history
from backend.config.settings import get_settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    print("Loading model artifacts...")
    yield
    print("Shutting down...")


app = FastAPI(
    title="AI Healthcare Assistant API",
    description="Multi-modal medical assessment API with NLP, CV, and Speech AI.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(assessment.router, prefix="/api/v1", tags=["Assessment"])
app.include_router(voice.router, prefix="/api/v1", tags=["Voice"])
app.include_router(image.router, prefix="/api/v1", tags=["Image"])
app.include_router(report.router, prefix="/api/v1", tags=["Report"])
app.include_router(history.router, prefix="/api/v1", tags=["History"])


@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}


@app.get("/")
async def api_root():
    return {
        "name": "AI Healthcare Assistant API",
        "status": "online",
        "docs": "/docs",
        "health": "/health",
    }
