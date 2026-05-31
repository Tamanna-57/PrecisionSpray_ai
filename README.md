# 🌱 PrecisionSpray AI

**The AI decision layer for low-pesticide farming.** Upload a field image →
detect weeds vs. crop → generate a **targeted spray-prescription map** → report
**how much pesticide that saves** vs. blanket spraying.

> This targets YC's *"AI for Low-Pesticide Agriculture"* thesis. The robot is just
> an actuator — the AI that decides *where* to spray is the value. This repo builds
> that perception + decision layer, end to end.

---

## Status (Week 1 foundation)

✅ Core spray-map / savings **engine** (pure-stdlib, fully unit-tested)
✅ FastAPI backend (`/detect`, `/spray-map`) with a **MockDetector** so it runs
   before a model exists
✅ Streamlit demo UI (upload → overlay + savings card)
✅ YOLOv8 training script + dataset guide
✅ Docker + docker-compose (Postgres/pgvector) + GitHub Actions CI

Detector is swappable: `MockDetector` today → `YoloDetector` once you train weights,
**no other code changes**.

---

## Quickstart

### 0. The fastest thing that works (no installs)
The engine is dependency-free — run its tests right now:
```bash
python3 tests/test_spray_map.py
```

### 1. Run the API
```bash
pip install -r backend/requirements.txt
cd backend && uvicorn app.main:app --reload --port 8000
# open http://localhost:8000/docs
```

### 2. Run the demo UI
```bash
pip install -r frontend/requirements.txt
streamlit run frontend/streamlit_app.py
```

### 3. Everything in Docker
```bash
docker compose up --build      # backend on :8000, Postgres on :5432
```

### 4. Train the real detector → plug it in
See [`ml/README.md`](ml/README.md). Then:
```bash
export DETECTOR=yolo YOLO_WEIGHTS=ml/weights/best.pt
```

---

## Project layout
```
backend/app/core/spray_map.py   # ★ tiling + savings engine (stdlib, tested)
backend/app/core/detector.py    # Detector interface: Mock + YOLO impls
backend/app/api/routes_detect.py# /detect, /spray-map
backend/app/main.py             # FastAPI app
frontend/streamlit_app.py       # demo UI
ml/train_yolo.py                # YOLOv8 training
tests/                          # engine + API tests
docker-compose.yml              # Postgres(pgvector) + backend
.github/workflows/ci.yml        # lint + tests
```

## Roadmap
Weekly plan in `PrecisionSpray_AI_Project_Plan.md`. Next up after this foundation:
Week 2 = train YOLOv8; Week 3 = wire real detections into the spray map; Week 4 =
JWT auth + Postgres persistence; Week 5 = Next.js frontend; Week 6 = RAG agronomist.

## Honest framing
The reduction % is **modeled** (treated-area vs. blanket) from imagery — a
decision-support metric, not a field-validated trial. The full see-and-spray
vision also needs robotics + biology; this repo is the **software intelligence
layer**.
