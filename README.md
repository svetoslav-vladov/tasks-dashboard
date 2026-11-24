# tasks-dashboard

Tiny read-only web dashboard (Python standard library only) that reads a tasks directory and shows open and done tasks with their PLAN.md.

Layout expected: open tasks are folders directly in the tasks directory, done tasks are folders in `done/`, all named `<YYYY-MM-DD>-<HHMMSS>-<slug>` and containing `PLAN.md`.

## Config (.env)

- `CONTAINER_NAME` container name
- `TASKS_DIR` host path of the tasks directory (mounted read-only at `/tasks`)
- `APP_PORT` port inside the container (default 8080)

## Run

    docker compose up -d --build

No ports are published. Reach it from a container on `proxy-network` at `http://tasks-dashboard:8080`, or test with:

    docker compose exec tasks-dashboard python -c "import urllib.request as u;print(u.urlopen('http://127.0.0.1:8080/healthz').read())"

Pages: `/`, `/task/<slug>`, `/healthz`.
