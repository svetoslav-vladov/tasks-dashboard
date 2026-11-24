# tasks-dashboard

Internal, read-only web dashboard for the workspace task plans (`/workspace/tasks`). It shows open and done tasks and renders each task's `PLAN.md`, highlighting what is not done yet.

Single file (`app.py`), Python standard library only: no pip packages, no JavaScript, no external assets.

## Access

Internal tool. The app has **no authentication** of its own:

- No ports are published; the container is only reachable on Docker networks.
- The gateway on `proxy-network` serves it and restricts access to local network and VPN IPs.
- The tasks directory is mounted read-only and the app never writes anything.

Do not publish a port or add a gateway host for it without the same IP restriction.

## Requirements

- Docker with Compose v2
- External Docker network `proxy-network` (shared with the gateway)
- Host path of the tasks directory

## Setup

    cp .env.example .env
    docker compose up -d --build

Gateway backend:

    set $backend http://tasks-dashboard:80;

## Configuration (.env)

| Key | Default | Description |
|---|---|---|
| `CONTAINER_NAME` | `tasks-dashboard` | Container name, also the hostname on the Docker networks |
| `TASKS_DIR` | `/mnt/SmallSSD/webdockers/DevEnv/workspace/tasks` | Host path of the tasks directory, mounted read-only at `/tasks` |
| `APP_PORT` | `80` | Port the app listens on inside the container |

Networks: `tasks-dashboard-network` (created by Compose) and `proxy-network` (external).

## Updating

- Task plans are read fresh on every request; changes show up on the next page load (pages auto-refresh every 30 s).
- Changes to `app.py` need a rebuild: `docker compose up -d --build`.

Health check: `GET /healthz` returns `ok` (also used by the image `HEALTHCHECK`).

## Pages

| Path | Content |
|---|---|
| `/` | Dashboard: latest open task as hero, other open tasks as a table (max 9), recently done list (5) |
| `/open`, `/done` | All open / done tasks as a table, 20 per page, `?page=N` |
| `/task/<slug>` | Rendered `PLAN.md`, "Not done" sidebar with progress, other files in the folder |
| `/healthz` | Health check |

## How plans are read

Task folders are named `<YYYY-MM-DD>-<HHMMSS>-<slug>` and contain `PLAN.md`. Open tasks are folders directly in the tasks directory, done tasks are in `done/`. Other folders and symlinks are ignored.

- **Title**: first `# ` heading (falls back to the folder name).
- **Date**: taken from the folder name.
- **Projects**: bullets under `## Projects touched`, or a `Projects: a, b` line.
- **Progress**: checkboxes (`- [x]` / `- [ ]`) plus rows of any table with a `Status` column. A status that starts with `done` (e.g. `done (user: ok)`) counts as done.
- **Not done**: unchecked items and table rows whose status is not done, grouped by `##` section.
- **Waiting badge**: shown on open tasks whose plan contains "waiting on user".
- **Model**: a `Model: Opus 5.5 (claude-opus-5-5)` line (first one, plain paragraph, outside code blocks, lists and tables); shown as a violet pill. Optional.
- **Session name**: a `Session name: project: task` line (usually added when the task is done); shown as a teal pill. Optional.

The built-in Markdown renderer supports headings, paragraphs, lists (one nesting level), checkboxes, tables, fenced code, inline code, bold, italic, links (http/https/relative only) and horizontal rules. All file content is HTML-escaped.

## Limitations

- Proof of concept: no tests, no auth, no search.
- `PLAN.md` files are read up to 2 MB.
- Every request parses the listed plans; fine for hundreds of tasks, not tuned beyond that.
