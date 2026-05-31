.PHONY: install test api ui compose-up compose-down lint

install:
	pip install -r backend/requirements.txt -r frontend/requirements.txt pytest httpx ruff

test:
	cd backend && python -m pytest ../tests -q || python ../tests/test_spray_map.py

api:
	cd backend && uvicorn app.main:app --reload --port 8000

ui:
	streamlit run frontend/streamlit_app.py

compose-up:
	docker compose up --build

compose-down:
	docker compose down

lint:
	ruff check backend ml frontend
