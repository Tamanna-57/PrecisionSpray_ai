"""Pydantic request/response models for the API."""
from __future__ import annotations

from pydantic import BaseModel, Field


class DetectionOut(BaseModel):
    label: str
    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float


class DetectResponse(BaseModel):
    width: int
    height: int
    detections: list[DetectionOut]


class SprayMapResponse(BaseModel):
    width: int
    height: int
    rows: int
    cols: int
    treated_cells: int
    total_cells: int
    treated_area_fraction: float
    reduction_pct: float = Field(..., description="Pesticide reduction vs blanket spraying (%)")
    chemical_blanket_l: float
    chemical_targeted_l: float
    chemical_saved_l: float
    cost_saved: float
    treat_labels: list[str]
    detections: list[DetectionOut]
    grid: list[list[bool]]


class HealthResponse(BaseModel):
    status: str
    detector: str
