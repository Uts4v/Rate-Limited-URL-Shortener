# Docker (Dev)

## Files/locations

- `backend/Dockerfile` — Django container (runs `manage.py runserver` on `0.0.0.0:8000`)
- `frontend/Dockerfile` — static frontend container (runs `python -m http.server` on `0.0.0.0:5500`)
- `docker-compose.yml` — runs both containers together

## Run

From the repo root:

```bash
docker compose up --build
```

Open:

- Frontend: http://localhost:5500
- Backend: http://localhost:8000

## Stop

```bash
docker compose down
```

## Live updates (bind mounts)

`docker-compose.yml` bind-mounts your local folders into the containers:

- `./backend:/app` (Django code)
- `./frontend:/site` (static files)

So changes you make locally reflect immediately inside containers. Django’s dev server auto-reloads on Python code changes; the frontend updates on browser refresh.

## Networking notes

- `docker compose` creates a private network for the project.
- Containers can talk to each other by service name (for example `http://backend:8000` from inside the `frontend` container).
- Your browser is **outside** Docker, so frontend JavaScript should call the backend via the host-mapped port: `http://localhost:8000`.
