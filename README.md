# tasks-dashboard

Tiny read-only web dashboard (Python standard library only) that reads a tasks directory and shows open and done tasks with their PLAN.md.

Layout expected: open tasks are folders directly in the tasks directory, done tasks are folders in `done/`, all named `<YYYY-MM-DD>-<HHMMSS>-<slug>` and containing `PLAN.md`.

## Config (.env)

- `CONTAINER_NAME` container name
- `TASKS_DIR` host path of the tasks directory (mounted read-only at `/tasks`)
- `APP_PORT` port inside the container (default 80)

## Run

    docker compose up -d --build

No ports are published. The gateway on `proxy-network` serves it with:

    set $backend http://tasks-dashboard:80;

Pages: `/` (dashboard: latest open task hero, other open table, recently done list), `/open` and `/done` (20 per page, `?page=N`), `/task/<slug>` (plan plus a "Not done" sidebar), `/healthz`.
