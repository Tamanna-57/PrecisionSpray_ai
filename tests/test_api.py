"""
API smoke tests (require fastapi + httpx + pillow installed):

    pip install -r backend/requirements.txt pytest httpx
    pytest tests/test_api.py
"""
import io
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

fastapi = pytest.importorskip("fastapi")
pytest.importorskip("PIL")
from fastapi.testclient import TestClient  # noqa: E402
from PIL import Image  # noqa: E402

from app.main import app  # noqa: E402

client = TestClient(app)


def _png_bytes(w=256, h=256):
    buf = io.BytesIO()
    Image.new("RGB", (w, h), (40, 120, 40)).save(buf, format="PNG")
    return buf.getvalue()


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_detect_returns_boxes():
    r = client.post("/api/detect", files={"file": ("f.png", _png_bytes(), "image/png")})
    assert r.status_code == 200
    body = r.json()
    assert body["width"] == 256 and body["height"] == 256
    assert isinstance(body["detections"], list)


def test_spray_map_metrics():
    r = client.post(
        "/api/spray-map?rows=10&cols=10",
        files={"file": ("f.png", _png_bytes(), "image/png")},
    )
    assert r.status_code == 200
    body = r.json()
    assert 0.0 <= body["reduction_pct"] <= 100.0
    assert body["total_cells"] == 100
    assert len(body["grid"]) == 10
