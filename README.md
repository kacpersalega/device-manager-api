# Device Manager API

A small REST API for managing network devices (routers) and an integration
client that talks to it. Built to practise REST API design and robust
HTTP integrations (timeouts, retries, error handling).

## Features
- FastAPI server with CRUD for devices, Pydantic validation, proper status codes (201/204/404/409/422)
- Python client (`requests`) with timeouts, retries with exponential backoff for 429/5xx, custom `ApiError`, logging
- Integration script: bulk firmware upgrade, idempotent re-runs
- pytest tests for server (TestClient) and client (mocked HTTP)
- Docker Compose: server + client with one command

## Run with Docker
docker compose up --build
# API docs: http://localhost:8000/docs

## Run locally
```bash 
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn server.main:app --reload
python -m client.main
python -m pytest -v
```

## Example requests
(tu wklej komendy curl z kroku 4)

## Design decisions
- In-memory storage to keep the focus on the API; next step: SQLite/PostgreSQL
- Retries only for idempotent methods (GET/PUT/DELETE), never for POST
- Client gets the server URL from the API_URL environment variable