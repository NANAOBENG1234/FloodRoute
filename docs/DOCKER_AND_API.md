# Docker and Local API (Synthetic Demo)

## Prerequisites
- Docker Desktop / Docker Engine with Compose v2 (`docker compose`)
- No secrets required. Local synthetic data only.

## Build
From repo root:
```powershell
docker compose build
```

## Run the app (API + static dispatcher UI)
```powershell
docker compose up --build
```
- UI: http://127.0.0.1:8000/
- Health: http://127.0.0.1:8000/health

The API binds to `0.0.0.0` inside the container and is published to `127.0.0.1` on the host by compose. No authentication (local development only).

## Run tests (inside Docker)
```powershell
docker compose run --rm test
```
Run a single test:
```powershell
docker compose run --rm test python -m pytest -q tests/test_vertical_slice.py -k confirm
```

## View logs / stop / clean up
```powershell
docker compose logs -f api
docker compose down
docker compose down --remove-orphans
```

## API endpoints (v1, JSON)
- `GET /health`
- `GET /api/v1/scenario`
- `GET /api/v1/graph`
- `GET /api/v1/units`
- `POST /api/v1/incidents` (body: `segment_id` or `affected_segment_ids`, `severity`, `description`)
- `POST /api/v1/scenario/reset`
- `POST /api/v1/recommendations` (body: `method` = B0|B1|P1|P2)
- `POST /api/v1/dispatch/confirm`
- `POST /api/v1/dispatch/reject` (requires `reason`)
- `POST /api/v1/dispatch/override` (requires `override_unit_id`, `reason`)
- `GET /api/v1/dispatch/history`

## Notes
- Synthetic simulation only; not real dispatch.
- Invalid dispatch attempts return 400 and do not append history.
- Graph fixture is immutable; reset clears scenario state.

## Browser E2E (Playwright, Docker)
Runs Playwright against the running `api` service (Dockerized).

```powershell
docker compose up -d --build
docker compose --profile e2e run --rm e2e
```

Playwright config (in `e2e/playwright.config.js`) writes an HTML report to `e2e/playwright-report/` and retains failure screenshots/traces in `e2e/test-results/` (screenshots/traces: on-failure/retain-on-failure). These generated outputs are ignored by Git.
