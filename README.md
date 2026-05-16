# Sano url short, Rate-Limit and Analytics

Fullstack url short builder assessment.

- Backend: Django + SQLite
- Frontend: vanilla HTML/CSS/JS and Chart.js

## What it does
-  creates a 6-character alias for a long URL
-  redirects to the original URL and records a click
-  lists shortened URLs with click counts
-  returns 7-day click history for a single alias

Rate limiting: one IP can shorten 5 URLs per minute. If exceeded, the API returns 429 with a retry_after value (60 second).

## Repo layout

- `backend` Django project (`config`) + app (`shortener`)
- `frontend` static UI (served as plain files)
- `docker-compose.yml` runs both services for development

## How to run with Docker
run this in a main folder:

docker compose up --build

- Frontend: http://localhost:5500
- Backend: http://localhost:8000

To Stop:
docker compose down

## Run locally

Backend:

powershell:

cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 0.0.0.0:8000

Frontend:

powershell:

cd frontend
python -m http.server 5500

Open http://localhost:5500

## API examples

### Shorten

```bash
curl -X POST http://localhost:8000/api/shorten/ ^
  -H "Content-Type: application/json" ^
  -d "{\"url\":\"https://example.com\"}"
```

Success:

```json
{ "alias": "a1b2c3", "short_url": "http://localhost:8000/a1b2c3/" }
```

Rate limited:

```json
{ "error": "Rate limit exceeded", "retry_after": 60 }
```

### Analytics list

```bash
curl http://localhost:8000/api/analytics/
```

### Analytics chart (7 days)

```bash
curl "http://localhost:8000/api/analytics/?alias=a1b2c3"
```

## Rate limiter implementation (backend)

Implemented in `backend/shortener/middleware.py` and wired in `backend/config/settings.py`.

- 60-second window per IP (keyed by `REMOTE_ADDR`)
- Cache entry stores `{count, window_start}`
- When `count >= 5` within the window, the request is rejected with `429` and `retry_after = 60 - elapsed`