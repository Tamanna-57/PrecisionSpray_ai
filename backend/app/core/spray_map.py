"""
Spray-prescription map + pesticide-savings engine.

This is the HEART of PrecisionSpray AI and is intentionally written with the
standard library only (no numpy / no torch) so it is:
  * trivially testable and fast,
  * importable anywhere (API, Streamlit, notebooks, CI),
  * independent of whether a trained CV model exists yet.

Idea
----
A real "see-and-spray" rig divides a field into a grid of nozzle cells and only
opens a nozzle over a cell that contains a weed/pest. We replicate that decision
in software:

  1. Take detections (boxes) coming from the CV model (class = "weed"/"pest"/...).
  2. Overlay a grid of `rows x cols` spray cells on the image.
  3. Mark every cell that overlaps a "treat" detection.
  4. Compare the treated area against blanket spraying (which treats 100%).

The headline metric:  reduction_pct = (1 - treated_area_fraction) * 100
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, Sequence


# --------------------------------------------------------------------------- #
# Data types
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Detection:
    """One object found by the CV model. Coordinates are pixels: (x1,y1) top-left,
    (x2,y2) bottom-right, with x to the right and y downward (image convention)."""
    label: str
    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float = 1.0

    def clamped(self, width: int, height: int) -> "Detection":
        """Return a copy with the box clipped to the image bounds."""
        nx1 = _clamp(min(self.x1, self.x2), 0, width)
        ny1 = _clamp(min(self.y1, self.y2), 0, height)
        nx2 = _clamp(max(self.x1, self.x2), 0, width)
        ny2 = _clamp(max(self.y1, self.y2), 0, height)
        return Detection(self.label, nx1, ny1, nx2, ny2, self.confidence)


@dataclass
class CostModel:
    """Economics for translating treated-area into chemical + money saved."""
    chemical_rate_l_per_ha: float = 2.0   # litres of product per hectare (blanket label rate)
    field_area_ha: float = 1.0            # real-world area the image covers
    price_per_litre: float = 500.0        # currency units per litre of product


@dataclass
class SprayMapResult:
    rows: int
    cols: int
    grid: list[list[bool]]                # grid[r][c] == True -> spray this cell
    treated_cells: int
    total_cells: int
    treated_area_fraction: float          # 0..1
    reduction_pct: float                  # 0..100  (vs blanket spraying)
    # economics (populated when a CostModel is supplied)
    chemical_blanket_l: float = 0.0
    chemical_targeted_l: float = 0.0
    chemical_saved_l: float = 0.0
    cost_saved: float = 0.0
    treat_labels: tuple[str, ...] = field(default_factory=tuple)

    def as_dict(self) -> dict:
        return {
            "rows": self.rows,
            "cols": self.cols,
            "treated_cells": self.treated_cells,
            "total_cells": self.total_cells,
            "treated_area_fraction": round(self.treated_area_fraction, 4),
            "reduction_pct": round(self.reduction_pct, 2),
            "chemical_blanket_l": round(self.chemical_blanket_l, 4),
            "chemical_targeted_l": round(self.chemical_targeted_l, 4),
            "chemical_saved_l": round(self.chemical_saved_l, 4),
            "cost_saved": round(self.cost_saved, 2),
            "treat_labels": list(self.treat_labels),
            "grid": self.grid,
        }


# --------------------------------------------------------------------------- #
# Core algorithm
# --------------------------------------------------------------------------- #
DEFAULT_TREAT_LABELS = ("weed", "pest", "disease")


def build_spray_map(
    detections: Iterable[Detection],
    image_width: int,
    image_height: int,
    rows: int = 20,
    cols: int = 20,
    treat_labels: Sequence[str] = DEFAULT_TREAT_LABELS,
    min_confidence: float = 0.25,
    cost: CostModel | None = None,
) -> SprayMapResult:
    """
    Compute the treat/don't-treat grid and the pesticide-reduction metric.

    Parameters
    ----------
    detections      : boxes from the CV model.
    image_width/height : pixel size of the analysed image.
    rows, cols      : spray-grid resolution (number of nozzle cells).
    treat_labels    : which detection labels trigger spraying (case-insensitive).
    min_confidence  : ignore detections below this score.
    cost            : optional economics; if given, fills chemical/cost fields.

    A cell is sprayed if ANY qualifying detection overlaps it (area overlap > 0).
    """
    if image_width <= 0 or image_height <= 0:
        raise ValueError("image_width and image_height must be positive")
    if rows <= 0 or cols <= 0:
        raise ValueError("rows and cols must be positive")

    treat_set = {l.lower() for l in treat_labels}
    grid = [[False] * cols for _ in range(rows)]

    cell_w = image_width / cols
    cell_h = image_height / rows

    used_labels: set[str] = set()
    for det in detections:
        if det.label.lower() not in treat_set:
            continue
        if det.confidence < min_confidence:
            continue
        d = det.clamped(image_width, image_height)
        if d.x2 <= d.x1 or d.y2 <= d.y1:
            continue  # zero-area box after clamping
        used_labels.add(det.label.lower())

        # Range of grid cells the box touches.
        c_start = int(d.x1 // cell_w)
        c_end = int((d.x2 - _EPS) // cell_w)
        r_start = int(d.y1 // cell_h)
        r_end = int((d.y2 - _EPS) // cell_h)

        c_start = _clamp(c_start, 0, cols - 1)
        c_end = _clamp(c_end, 0, cols - 1)
        r_start = _clamp(r_start, 0, rows - 1)
        r_end = _clamp(r_end, 0, rows - 1)

        for r in range(r_start, r_end + 1):
            row = grid[r]
            for c in range(c_start, c_end + 1):
                row[c] = True

    total_cells = rows * cols
    treated_cells = sum(1 for row in grid for v in row if v)
    treated_fraction = treated_cells / total_cells if total_cells else 0.0
    reduction_pct = (1.0 - treated_fraction) * 100.0

    result = SprayMapResult(
        rows=rows,
        cols=cols,
        grid=grid,
        treated_cells=treated_cells,
        total_cells=total_cells,
        treated_area_fraction=treated_fraction,
        reduction_pct=reduction_pct,
        treat_labels=tuple(sorted(used_labels)),
    )

    if cost is not None:
        blanket = cost.chemical_rate_l_per_ha * cost.field_area_ha
        targeted = blanket * treated_fraction
        result.chemical_blanket_l = blanket
        result.chemical_targeted_l = targeted
        result.chemical_saved_l = blanket - targeted
        result.cost_saved = (blanket - targeted) * cost.price_per_litre

    return result


# --------------------------------------------------------------------------- #
# Small helpers
# --------------------------------------------------------------------------- #
_EPS = 1e-9


def _clamp(v, lo, hi):
    return max(lo, min(hi, v))
