# PrecisionSpray AI

The AI Decision Layer for Low-Pesticide Farming

Detailed Project Plan & Build Brief — prepared for handoff to an AI coding assistant (e.g. Claude Code).


## 0. How to use this document

This is a complete build brief. Hand it to an AI coding assistant and start at Week 1. Each section is self-contained: the architecture, tech stack, datasets, week-by-week milestones, and a definition-of-done checklist. Where a choice is open, a recommended default is given.


## 1. Context & Motivation

This is a portfolio / placement project for an AI-ML undergraduate. The goal is one full-fledged, deployed software product (not a notebook classifier) with real AI integration, measurable impact, and a complete deployment story.

Why this project: It targets the YC (Garry Tan) thesis "AI for Low-Pesticide Agriculture" — pesticide overuse is an existential problem, and the breakthrough is that AI can now SEE and identify individual weeds/pests in real time, enabling treating one plant instead of blanketing a whole field (up to ~90% less pesticide). That thesis has three pillars: biology, robotics, and AI perception/decision. Biology and robotics need labs/hardware; the AI decision layer is pure software — and it is the part that creates the value. That is the part this project builds.

> Interview hook: "This targets YC's low-pesticide-agriculture thesis. The robot is just an actuator — the AI that decides where to spray is the value. I built that perception + decision layer and measured a __% pesticide reduction."


## 2. The Big Idea

A full-stack platform where a farmer/agronomist uploads a field image; an AI detects weeds vs. crop (and pest/disease hotspots) per region; the system generates a targeted spray-prescription map; and it reports how much pesticide that saves versus blanket spraying. That savings percentage is the headline impact metric — the literal embodiment of the thesis. No robot required; the intelligence is the product.


## 3. Features (what makes it full-fledged, not a classifier)

| Feature | What it does |
| --- | --- |
| Auth & roles | Farmer / agronomist / admin; each user has saved field history |
| Field image ingestion | Upload phone/drone field photos (or image tiles) |
| Weed-vs-crop detection (CV core) | Object detection / segmentation marking weeds & crop per region |
| Pest/disease hotspots + severity | Where the problem is and how severe |
| Spray-prescription map | A treat / don't-treat (and dose-level) grid over the field |
| Pesticide-reduction metric (headline) | reduction % = 1 - (treated area / total area) + cost saved |
| LLM agronomist assistant (RAG) | Cited min-dose, bio-alternatives (microbe/RNA), safe-harvest advice |
| Dashboard & analytics | Field history, cumulative chemical saved, hotspot trends, cost over time |
| Evaluation harness | Detection mAP/IoU + measured reduction on held-out fields |


## 4. Architecture

```
        +------------------------------------------+
        | Frontend (Next.js + Tailwind)            |
        | - Upload field image                     |
        | - View detection overlay + spray map     |
        | - Savings dashboard / field history       |
        | - 'Ask the agronomist' chat (RAG)         |
        +-------------------+----------------------+
                            | REST / SSE
                            v
        +------------------------------------------+
        | Backend API (FastAPI)                    |
        | - Auth (JWT, roles)                      |
        | - Inference orchestration                |
        | - Spray-map + savings computation        |
        | - Advisory (dose / residue / bio-alt)    |
        | - RAG agronomist endpoint                |
        +---+-------------+--------------+---------+
            v             v              v
   +-------------+ +-----------+ +------------------+
   | CV model    | | Postgres  | | LLM + Vector DB  |
   | PyTorch     | | +pgvector | | RAG over IPM /   |
   | YOLOv8/-seg | | users,    | | pesticide-safety |
   |             | | fields,   | | docs; citations  |
   |             | | runs,maps | |                  |
   +-------------+ +-----------+ +------------------+
            ^
   +----------------------+
   | Background worker     | (heavy inference / batch tiles)
   | Celery+Redis or BG    |
   +----------------------+

```

Deploy: Docker + docker-compose locally; backend on Render/Railway/Cloud Run; frontend on Vercel; managed Postgres; GitHub Actions CI/CD; model weights on Hugging Face Hub.


## 5. Recommended Tech Stack

| Concern | Choice | Why |
| --- | --- | --- |
| CV model | PyTorch + Ultralytics YOLOv8 (-seg for masks) | SOTA, fast to train, great viz; matches 'real-time detection' |
| Backend | FastAPI | One language for AI + API; async; auto Swagger docs |
| Frontend | Next.js + React + Tailwind (Streamlit first to ship fast) | Strong keyword; image overlays look great |
| Database | PostgreSQL + pgvector | App data AND RAG embeddings in one DB |
| LLM / RAG | LangChain/LlamaIndex + API LLM (or Ollama/Llama) | Cited agronomist assistant |
| Embeddings | sentence-transformers (free, local) | Shows understanding of embeddings |
| Background jobs | Celery + Redis (or FastAPI BackgroundTasks for MVP) | Async inference = production-like |
| Packaging | Docker + docker-compose | The core deployment skill to learn |
| Hosting | Backend: Render/Railway/Cloud Run; Frontend: Vercel; DB: managed Postgres | Free tiers, real public URLs |
| CI/CD | GitHub Actions | Recruiters value visible CI |
| Experiment tracking | Weights & Biases (free) | Logs training; looks professional |

Beginner-friendly path: train the YOLO model first (Colab/Kaggle GPU), wrap in FastAPI + Streamlit, deploy early, then upgrade the frontend to Next.js and add the RAG assistant.


## 6. Data Sources (all public, free)


### Weed vs. crop detection (the core)

- CropAndWeed, WeedMap, Sugar Beets / Weed datasets, PhenoBench, DeepWeeds (9-class weed), Plant Seedlings (crop vs weed seedlings).
- Roboflow Universe — many labeled, ready-to-train weed/crop detection sets (fastest start).

### Pest / disease hotspots

- PlantVillage (leaf disease, ~54k images, 38 classes), IP102 (102 insect-pest classes).

### Advisory / RAG knowledge base

- IPM (Integrated Pest Management) guides, agri-extension docs, pesticide labels, bio-alternative (microbial/RNA biopesticide) literature.
- PPDB (DT50 half-lives) + FSSAI/Codex/EU MRL tables for the residue / safe-harvest calc: R(t)=R0*exp(-k*t), k=ln2/DT50; safe day = smallest t with R(t) <= MRL.
> Pesticide-reduction metric (headline): blanket spray treats 100% of area; PrecisionSpray treats only weed/pest regions -> reduction % = 1 - (treated area / total area). Report this number.


## 7. Literature / Citations

Eli-Chukwu, N. C. (2019). "Applications of Artificial Intelligence in Agriculture: A Review." Engineering, Technology & Applied Science Research (ETASR), Vol. 9(4), pp. 4377-4383.

- This is a REVIEW/SURVEY paper — it contains NO downloadable dataset. It surveys prior AI-in-agriculture work (weed detection, disease detection, irrigation, yield prediction, soil/crop monitoring) using expert systems, ANNs, and fuzzy logic.
- Use it as a foundational citation in the Introduction / Literature Review to motivate the project — not as a data source.
- Pair it with the Garry Tan / YC 'AI for Low-Pesticide Agriculture' thesis for the 'why now' framing, plus 1-2 recent (2022-2024) precision-agriculture / see-and-spray survey papers for currency (the 2019 review is dated).

## 8. What Makes It Stand Out (build at least 3-4)

1. Spray-prescription map (treat/don't-treat grid), not just bounding boxes.
1. Quantified pesticide-reduction % + cost saved — the impact number.
1. LLM agronomist with citations + min-dose + bio-alternatives (RNA/microbe) advice.
1. Residue-aware safe-harvest date (MRL + decay) — scientific depth.
1. Multi-user dashboard with cumulative savings over time.
1. Evaluation harness: detection mAP/IoU + reduction on held-out fields.
1. Deployed with a public URL, Docker, CI/CD.

## 9. Week-by-Week Roadmap (~7-8 weeks)


### Week 1 — Setup, data, deploy-first

- New repo, env, README stub, Weights & Biases.
- Grab a Roboflow weed/crop dataset; explore; pick 1-2 crops to stay sharp.
- Stand up FastAPI + Postgres + Docker locally; deploy an empty skeleton to the cloud by ~day 5 (solve deployment early).
- Set up GitHub Actions (lint + test).

### Week 2 — CV core v1

- Train YOLOv8 weed-vs-crop detector (Colab/Kaggle GPU); log to W&B.
- Target a solid mAP; visualize detections; save weights.

### Week 3 — Spray map + savings metric

- Tile the field image into a grid; mark cells containing weeds/pests as 'treat'.
- Compute pesticide-reduction % + estimated cost saved; render the spray-map overlay.

### Week 4 — Backend API + auth

- FastAPI: /detect (image -> detections), /spray-map (-> map + savings); JWT auth; field/run models in Postgres.
- Swagger docs; tests.

### Week 5 — Frontend + integration

- Streamlit (or Next.js): upload -> detection overlay + spray map + savings card + field history.
- Wire frontend -> API; handle errors; SSE if streaming.

### Week 6 — LLM agronomist (RAG) + residue advisory

- pgvector RAG over IPM/pesticide-safety/bio-alternative docs; cited answers; 'don't know' guardrail.
- Add min-dose lookup + residue safe-harvest calc as a tool/endpoint.

### Week 7 — Productionize & polish

- Finalize cloud deploy (backend + Vercel frontend + managed Postgres); Docker hardening; rate limiting, logging.
- Evaluation harness: report mAP/IoU + reduction %.
- Strong README: problem (quote the YC thesis), architecture diagram, screenshots, live link, metrics, run steps. Record demo video.

### Week 8 (stretch) — pick one

- Drone/large-image tiling pipeline, OR variable-rate dosing (dose per severity), OR open-source LLM mode (Ollama), OR mobile-responsive capture flow.
Weeks 1-7 alone = a complete, deployed, impressive product. Week 8 is bonus.


## 10. Resume Bullets You'll Earn (fill blanks with real numbers)

- Built and deployed PrecisionSpray AI, the AI decision layer for low-pesticide farming (PyTorch/YOLOv8 + FastAPI + Next.js + PostgreSQL/pgvector, Dockerized on Render + Vercel with GitHub Actions CI/CD).
- Trained a weed-vs-crop detection model (__ mAP) and generated targeted spray-prescription maps that cut modeled pesticide use by __% vs. blanket spraying.
- Integrated an LLM agronomist assistant (RAG) giving cited minimum-dose, bio-alternative, and residue-aware safe-harvest recommendations.
- Shipped a multi-user dashboard with cumulative savings analytics and an evaluation harness (mAP/IoU + reduction metrics).

## 11. Definition of Done — Verification Checklist

- Upload a field image -> weeds/crop detected with a clear overlay.
- System outputs a spray-prescription map + a pesticide-reduction % + cost saved.
- Agronomist chat gives a cited answer + a min-dose / safe-harvest recommendation; says 'I don't know' when off-doc.
- Two users have isolated field histories; dashboard shows cumulative savings.
- Eval script prints detection mAP/IoU + reduction on held-out images -> numbers in README.
- Live public URL works from a phone (the deployment proof).
- README: YC-thesis framing, architecture diagram, screenshots, live link, metrics, run steps. Demo video recorded.

## 12. Honest Framing (for interviews)

- The full YC vision also needs robotics + biology; this project builds the AI perception + decision layer — the value-creating, pure-software core. Stating this scoping shows maturity, not weakness.
- The reduction % is modeled (treated-area vs. blanket) on imagery — a decision-support metric, not a field-validated trial. Being upfront about this is a strength.

## 13. Decisions to Make at the Start

- Crops/weeds focus: pick 1-2 (a row crop with a good public weed dataset) — narrower = sharper demo.
- Detection vs. segmentation: start with YOLOv8 detection (faster); upgrade to -seg for per-pixel maps if ahead.
- Frontend: Streamlit-first then Next.js, vs. Next.js from day 1.
- LLM: hosted API (fastest) vs. open-source/Ollama ('no vendor lock-in' story).
- Include the RAG agronomist as core (recommended if time allows) vs. stretch.
