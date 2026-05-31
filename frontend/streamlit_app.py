"""
PrecisionSpray AI — Streamlit demo UI.

Runs self-contained: it imports the core engine + detector directly, so you can
demo the whole idea without the backend running. Set USE_API=1 to call the
FastAPI backend instead.

    pip install streamlit pillow
    streamlit run frontend/streamlit_app.py
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

import streamlit as st  # noqa: E402

from app.core.detector import get_detector  # noqa: E402
from app.core.spray_map import CostModel, build_spray_map  # noqa: E402
from app.core.viz import render_overlay  # noqa: E402

st.set_page_config(page_title="PrecisionSpray AI", page_icon="🌱", layout="wide")
st.title("🌱 PrecisionSpray AI")
st.caption("The AI decision layer for low-pesticide farming — treat one plant, not the whole field.")

with st.sidebar:
    st.header("Settings")
    rows = st.slider("Spray grid rows", 5, 60, 20)
    cols = st.slider("Spray grid cols", 5, 60, 20)
    field_area_ha = st.number_input("Field area (ha)", 0.1, 1000.0, 1.0)
    rate = st.number_input("Label rate (L/ha)", 0.1, 50.0, 2.0)
    price = st.number_input("Price (per L)", 0.0, 100000.0, 500.0)
    st.markdown("---")
    st.write("Detector:", f"`{os.getenv('DETECTOR', 'mock')}`")

uploaded = st.file_uploader("Upload a field image", type=["jpg", "jpeg", "png"])

if uploaded:
    image_bytes = uploaded.read()
    try:
        from PIL import Image
        import io
        w, h = Image.open(io.BytesIO(image_bytes)).size
    except Exception:
        w, h = 1024, 1024

    dets = get_detector().predict(image_bytes, w, h)
    cost = CostModel(chemical_rate_l_per_ha=rate, field_area_ha=field_area_ha, price_per_litre=price)
    res = build_spray_map(dets, w, h, rows=rows, cols=cols, cost=cost)

    c1, c2 = st.columns([3, 2])
    with c1:
        st.subheader("Detection + spray map")
        try:
            st.image(render_overlay(image_bytes, dets, res), use_column_width=True)
        except Exception:
            st.image(image_bytes, use_column_width=True)
            st.info("Install Pillow to see the spray-map overlay.")
    with c2:
        st.subheader("Impact")
        st.metric("Pesticide reduction", f"{res.reduction_pct:.1f}%")
        st.metric("Chemical saved", f"{res.chemical_saved_l:.2f} L")
        st.metric("Cost saved", f"{res.cost_saved:,.0f}")
        st.write(f"Treated **{res.treated_cells}/{res.total_cells}** spray cells.")
        st.write(f"Detections: **{len(dets)}**")
else:
    st.info("Upload a field image to see the targeted spray map and pesticide savings.")
