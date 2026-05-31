"""Render a detection + spray-map overlay onto the uploaded image (needs Pillow)."""
from __future__ import annotations

import io

from app.core.spray_map import Detection, SprayMapResult


def render_overlay(
    image_bytes: bytes,
    detections: list[Detection],
    spray: SprayMapResult,
    treated_rgba=(255, 0, 0, 70),
    box_rgb=(255, 215, 0),
) -> bytes:
    """Return PNG bytes: original image + translucent red sprayed cells + weed boxes."""
    from PIL import Image, ImageDraw  # lazy import

    base = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
    w, h = base.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    cell_w = w / spray.cols
    cell_h = h / spray.rows
    for r in range(spray.rows):
        for c in range(spray.cols):
            if spray.grid[r][c]:
                x0, y0 = c * cell_w, r * cell_h
                draw.rectangle([x0, y0, x0 + cell_w, y0 + cell_h], fill=treated_rgba)

    for d in detections:
        draw.rectangle([d.x1, d.y1, d.x2, d.y2], outline=box_rgb, width=3)

    out = Image.alpha_composite(base, overlay).convert("RGB")
    buf = io.BytesIO()
    out.save(buf, format="PNG")
    return buf.getvalue()
