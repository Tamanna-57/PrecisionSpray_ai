"""FastAPI application entrypoint."""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes_detect import router as detect_router
from app.config import settings
from app.schemas import HealthResponse

app = FastAPI(
    title=settings.APP_NAME,
    description="The AI decision layer for low-pesticide farming.",
    version="0.1.0",
)

# Permissive CORS for local dev; tighten for production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(detect_router)


@app.get("/health", response_model=HealthResponse, tags=["meta"])
def health():
    return HealthResponse(status="ok", detector=settings.DETECTOR)


@app.get("/", tags=["meta"])
def root():
    return {"name": settings.APP_NAME, "docs": "/docs", "health": "/health"}
