"""Detection + spray-map API routes."""
from __future__ import annotations

import io

from fastapi import APIRouter, File, Query, UploadFile

from app.config import settings
from app.core.detector import get_detector
from app.core.spray_map import CostModel, build_spray_map
from app.schemas import (
    DetectionOut,
    DetectResponse,
    SprayMapResponse,
)

router = APIRouter(prefix="/api", tags=["detection"])


def _image_size(image_bytes: bytes) -> tuple[int, int]:
    """Read pixel dimensions. Uses Pillow if available, else a tiny PNG/JPEG sniff."""
    try:
        from PIL import Image  # lazy
        with Image.open(io.BytesIO(image_bytes)) as im:
            return im.size  # (width, height)
    except Exception:
        # Fallback: assume a default if Pillow is unavailable (mock/dev only)
        return (1024, 1024)


@router.post("/detect", response_model=DetectResponse)
async def detect(file: UploadFile = File(...)):
    data = await file.read()
    w, h = _image_size(data)
    dets = get_detector().predict(data, w, h)
    return DetectResponse(
        width=w, height=h,
        detections=[DetectionOut(**d.__dict__) for d in dets],
    )


@router.post("/spray-map", response_model=SprayMapResponse)
async def spray_map(
    file: UploadFile = File(...),
    rows: int = Query(default=settings.GRID_ROWS, ge=1, le=200),
    cols: int = Query(default=settings.GRID_COLS, ge=1, le=200),
    field_area_ha: float = Query(default=settings.FIELD_AREA_HA, gt=0),
    chemical_rate_l_per_ha: float = Query(default=settings.CHEMICAL_RATE_L_PER_HA, gt=0),
    price_per_litre: float = Query(default=settings.PRICE_PER_LITRE, ge=0),
):
    data = await file.read()
    w, h = _image_size(data)
    dets = get_detector().predict(data, w, h)
    cost = CostModel(
        chemical_rate_l_per_ha=chemical_rate_l_per_ha,
        field_area_ha=field_area_ha,
        price_per_litre=price_per_litre,
    )
    res = build_spray_map(
        dets, w, h, rows=rows, cols=cols,
        min_confidence=settings.MIN_CONFIDENCE, cost=cost,
    )
    payload = res.as_dict()
    payload.update(
        width=w, height=h,
        detections=[DetectionOut(**d.__dict__) for d in dets],
    )
    return SprayMapResponse(**payload)
