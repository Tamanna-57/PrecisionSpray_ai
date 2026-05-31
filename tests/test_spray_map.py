"""
Tests for the spray-map engine.

Runs two ways:
  * `pytest`                  (CI)
  * `python3 tests/test_spray_map.py`   (no dependencies needed)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.core.spray_map import (  # noqa: E402
    CostModel,
    Detection,
    build_spray_map,
)


def test_no_detections_means_full_reduction():
    res = build_spray_map([], image_width=100, image_height=100, rows=10, cols=10)
    assert res.treated_cells == 0
    assert res.reduction_pct == 100.0
    assert res.treated_area_fraction == 0.0


def test_single_small_weed_treats_one_cell():
    # image 100x100, 10x10 grid -> each cell is 10x10 px.
    # a tiny weed fully inside cell (0,0)
    det = Detection("weed", 1, 1, 5, 5, confidence=0.9)
    res = build_spray_map([det], 100, 100, rows=10, cols=10)
    assert res.treated_cells == 1
    assert res.grid[0][0] is True
    # 1 of 100 cells -> 99% reduction
    assert round(res.reduction_pct, 2) == 99.0


def test_box_spanning_cell_boundary_treats_both_cells():
    # box from x=8..12 crosses the boundary between col 0 and col 1
    det = Detection("weed", 8, 1, 12, 5, confidence=0.9)
    res = build_spray_map([det], 100, 100, rows=10, cols=10)
    assert res.grid[0][0] is True
    assert res.grid[0][1] is True
    assert res.treated_cells == 2


def test_full_cover_means_zero_reduction():
    det = Detection("weed", 0, 0, 100, 100, confidence=1.0)
    res = build_spray_map([det], 100, 100, rows=10, cols=10)
    assert res.treated_cells == res.total_cells == 100
    assert res.reduction_pct == 0.0


def test_non_treat_labels_are_ignored():
    # a "crop" detection must NOT trigger spraying
    det = Detection("crop", 0, 0, 100, 100, confidence=1.0)
    res = build_spray_map([det], 100, 100, rows=10, cols=10)
    assert res.treated_cells == 0
    assert res.reduction_pct == 100.0


def test_low_confidence_is_filtered():
    det = Detection("weed", 1, 1, 5, 5, confidence=0.10)
    res = build_spray_map([det], 100, 100, rows=10, cols=10, min_confidence=0.25)
    assert res.treated_cells == 0


def test_box_clamped_to_image_bounds():
    # box partly outside the image should still work and not crash
    det = Detection("weed", 90, 90, 200, 200, confidence=0.9)
    res = build_spray_map([det], 100, 100, rows=10, cols=10)
    assert res.grid[9][9] is True
    assert res.treated_cells == 1


def test_cost_model_savings_math():
    # cover exactly half the field -> half the chemical -> half the cost saved
    # left half: x 0..50 of a 100-wide image, full height
    det = Detection("weed", 0, 0, 50, 100, confidence=1.0)
    cost = CostModel(chemical_rate_l_per_ha=2.0, field_area_ha=10.0, price_per_litre=500.0)
    res = build_spray_map([det], 100, 100, rows=10, cols=10, cost=cost)
    assert res.treated_area_fraction == 0.5
    assert res.chemical_blanket_l == 20.0          # 2 L/ha * 10 ha
    assert res.chemical_targeted_l == 10.0
    assert res.chemical_saved_l == 10.0
    assert res.cost_saved == 5000.0                # 10 L * 500


def test_invalid_inputs_raise():
    for kwargs in ({"image_width": 0, "image_height": 100},
                   {"image_width": 100, "image_height": 100, "rows": 0}):
        try:
            build_spray_map([], **kwargs)  # type: ignore[arg-type]
        except ValueError:
            pass
        else:
            raise AssertionError(f"expected ValueError for {kwargs}")


# --------------------------------------------------------------------------- #
# Dependency-free runner
# --------------------------------------------------------------------------- #
if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for t in tests:
        try:
            t()
            print(f"PASS  {t.__name__}")
        except Exception as e:  # noqa: BLE001
            failed += 1
            print(f"FAIL  {t.__name__}: {e}")
    print(f"\n{len(tests) - failed}/{len(tests)} passed")
    sys.exit(1 if failed else 0)
