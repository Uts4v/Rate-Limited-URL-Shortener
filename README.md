# Sano url shortener assesment with Rate-Limit and Analytics

This is my assessment givem by grespr for fullstack developer intern 
Fullstack url short builder assessment.

- Backend: Django + SQLite
- Frontend: vanilla HTML/CSS/JS and Chart.js

## Personal Note

This project was completed as part of the Grespr Full Stack Developer Internship assessment.

While working on this project, I faced many new concepts because I am still learning Django development. Before this, I had mainly built a simple book-selling website called CoffBook, so building a rate-limited URL shortener with analytics, APIs, and Docker was completely new to me.

At first, I did not understand how URL shortening, redirection, middleware, analytics tracking, and API communication worked together. Since the assessment duration was only 4 days, I had to learn and build at the same time. I spent time watching tutorials, reading documentation, experimenting with the code, and debugging errors step by step.

The most challenging part for me was understanding the custom rate limiter middleware and how requests are processed in Django. I also learned how APIs work between frontend and backend using JSON and fetch requests, how click analytics can be tracked and grouped by date, and how Docker containers are used to run multiple services together.

During development, I faced many issues such as routing problems, syntax errors, frontend-backend connection issues, Docker port conflicts, and analytics bugs. I managed them by testing each feature separately, checking logs carefully, and improving the project incrementally.

Even though this project was challenging within the short time frame, it helped me learn a lot about Django, REST APIs, debugging, Docker, and full-stack application structure in a practical way.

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