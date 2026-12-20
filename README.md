# Device Manager API

A small REST API for managing network devices (routers) and an integration
client that talks to it. Built to practise REST API design and robust
HTTP integrations (timeouts, retries, error handling).

## Features

- FastAPI server with CRUD for devices, Pydantic validation and proper status codes (201/204/404/409/422)
- Python client (`requests`) with timeouts, retries with exponential backoff for 429/5xx, a custom `ApiError` and logging
- Integration script: creates devices and runs a bulk firmware upgrade; safe to re-run (idempotent)
- pytest tests for the server (TestClient) and the client (mocked HTTP)
- Docker Compose: server and client with one command

## Run with Docker

```bash
docker compose up --build
```

API docs (Swagger UI): http://localhost:8000/docs

## Run locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn server.main:app --reload     # terminal 1
python -m client.main                # terminal 2
python -m pytest -v
```

## Example requests

```bash
# create (201)
curl -i -X POST localhost:8000/devices \
  -H "Content-Type: application/json" \
  -d '{"serial": "SN-001", "model": "AX3000", "firmware": "1.0.0"}'

# list, filter
curl localhost:8000/devices
curl "localhost:8000/devices?status=online"

# partial update (200)
curl -i -X PATCH localhost:8000/devices/1 \
  -H "Content-Type: application/json" -d '{"status": "online"}'

# errors: 404, 422
curl -i localhost:8000/devices/999
curl -i -X POST localhost:8000/devices -H "Content-Type: application/json" \
  -d '{"serial": "x", "model": "", "firmware": "abc"}'

# delete (204)
curl -i -X DELETE localhost:8000/devices/1
```

## API

| Method | Path | Success | Errors |
| --- | --- | --- | --- |
| GET | `/health` | 200 | |
| GET | `/devices?status=online` | 200 | 422 |
| GET | `/devices/{id}` | 200 | 404 |
| POST | `/devices` | 201 | 409, 422 |
| PATCH | `/devices/{id}` | 200 | 404, 422 |
| DELETE | `/devices/{id}` | 204 | 404 |

## Design decisions

- In-memory storage to keep the focus on the API; next step: SQLite/PostgreSQL
- Retries only for idempotent methods (GET/PUT/DELETE), never for POST
- The client reads the server URL from the `API_URL` environment variable (`server` inside Docker Compose, `localhost` locally)
- The client waits for `/health` before starting, because `depends_on` only orders container startup