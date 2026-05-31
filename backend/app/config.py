"""Centralised settings, read from environment variables (12-factor style)."""
from __future__ import annotations

import os


class Settings:
    APP_NAME: str = "PrecisionSpray AI"
    DETECTOR: str = os.getenv("DETECTOR", "mock")

    # Spray-grid defaults
    GRID_ROWS: int = int(os.getenv("GRID_ROWS", "20"))
    GRID_COLS: int = int(os.getenv("GRID_COLS", "20"))
    MIN_CONFIDENCE: float = float(os.getenv("MIN_CONFIDENCE", "0.25"))

    # Cost-model defaults (overridable per request)
    CHEMICAL_RATE_L_PER_HA: float = float(os.getenv("CHEMICAL_RATE_L_PER_HA", "2.0"))
    FIELD_AREA_HA: float = float(os.getenv("FIELD_AREA_HA", "1.0"))
    PRICE_PER_LITRE: float = float(os.getenv("PRICE_PER_LITRE", "500.0"))

    # Database (used from Week 4 onward)
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", "postgresql+psycopg://postgres:postgres@localhost:5432/precisionspray"
    )


settings = Settings()
