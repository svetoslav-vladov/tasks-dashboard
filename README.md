# tasks-dashboard

Tasks Dashboard is a small, read-only web dashboard for task plans kept as Markdown files. Each task is a folder containing a `PLAN.md`; open tasks sit directly in the tasks folder, finished tasks are moved into its `done/` subfolder. The dashboard lists open and done tasks, renders each `PLAN.md`, and highlights what is not done yet. It reads the folder set by `TASKS_DIR`, mounted read-only, and never writes to it.

Single file (`app.py`), Python standard library only: no pip packages, no external assets, and the only JavaScript is a tiny inline script that copies session names to the clipboard on click. An About page is available at `/about`.

The app has no authentication of its own. By default the port is bound to `127.0.0.1` only; think before binding it to other interfaces.

## Quick start

    git clone <repository-url> tasks-dashboard
    cd tasks-dashboard
    cp .env.example .env
    docker compose up -d --build

Then open http://localhost:8080.

The default `.env.example` points `TASKS_DIR` to the bundled `example/tasks/` sample data, so the dashboard shows something right away.

Note: `docker-compose.yml` references an external Docker network `proxy-network`. If it does not exist on your machine, either create it with `docker network create proxy-network` or remove those lines (see "Optional: reverse-proxy network").

## Using your own tasks

Set `TASKS_DIR` in `.env` to your tasks folder, then run `docker compose up -d --build` again.

- Each task is a folder named `YYYY-MM-DD-HHMMSS-task-slug` containing a `PLAN.md`.
- Open tasks are folders directly in the tasks folder.
- Finished tasks are moved into the `done/` subfolder.
- Other folders and symlinks are ignored.

## PLAN.md format

`example/tasks/` contains sample plans and is the reference for the format. The dashboard reads:

- **Title**: first `# ` heading (falls back to the folder name).
- **Date**: taken from the folder name.
- **Model**: a `Model: Opus 5.5 (claude-opus-5-5)` line (first one, plain paragraph, outside code blocks, lists and tables). Optional.
- **Session name**: a `Session name: project: task` line, usually added when the task is done. Optional. Shown in a Session column on the done list, and click-to-copy wherever it appears.
- **Type**: a `Type: feature` line (for example research, feature, fix), same rules as Model. Optional. Shown lowercase as a badge and in its own column.
- **Mode**: a `Mode: interactive`, `Mode: normal` or `Mode: autonomous (confirmed 2026-02-20)` line, same rules as Model. Optional. The badge shows only the first word; the full value is kept as its tooltip. Put each header line (Model, Type, Mode) on its own line with a blank line between them, otherwise they merge into one paragraph. Old plans without these lines show `–`.
- **Projects**: bullets under `## Projects touched`, or a `Projects: a, b` line.
- **Task list with statuses**: checkboxes (`- [x]` / `- [ ]`) and rows of any table with a `Status` column. A status that starts with `done` (for example `done (user: ok)`) counts as done. These drive the progress bar.
- **Not done**: unchecked items and table rows whose status is not done, grouped by `##` section.
- **Waiting on user**: open tasks whose plan contains the text "waiting on user" get a waiting badge, so open questions for the user stand out.

### Modes

For the dashboard, Type and Mode are just labels: it shows them and does not act on them. Mode comes from the workflow these plans are written for, where a Claude Code main session (the orchestrator) plans the work, hands steps to subagents, reviews their results and commits. The user picks the mode when a chat becomes a task, and the plan records it:

- **interactive** (default): the main session runs as orchestrator, normally on Opus, and delegates reading, research and implementation to subagents. The user stays in the loop and answers questions as the task goes.
- **normal**: the user also stays in the loop, but it is a plain Claude session with no subagents, on any model. It reads, edits, updates the plan and commits on its own.
- **autonomous (confirmed YYYY-MM-DD)**: only on the user's explicit request, and only for a complete plan: every step has an ID (`w<wave>.<step>`), a full brief and its own subtask folder, and the decisions are answered in advance. A fresh orchestrator session runs the plan without the user, starting each step as a background child session in its own git worktree (see Subtasks). It reviews and merges one wave before starting the next. The date records when the user confirmed it.

Other header lines from that workflow, such as `Roadmap:`, `Claimed:` (a session is running the task) and `Started:`/`Finished:` on subtasks, are not read as fields. They show only as text on the task page.

### Subtasks

A task can be split into subtasks, each its own folder with its own `PLAN.md`. Name a subtask `<parent folder>__<step>-<slug>`, for example `2026-02-20-101500-my-task__w1.1-parser`. It belongs to the task folder with exactly the name before `__`, whether that parent is open or done.

- **Lists**: subtasks do not get their own rows. The parent's row shows a collapsible "N subtasks · M done" counter that lists each subtask with its open, done or waiting badge and its progress.
- **Done before the parent**: a finished subtask whose parent is still open appears in the done list on its own, with a `subtask` badge. Once the parent is done too, it is grouped under the parent.
- **Pages**: the parent's page has a Subtasks section; a subtask's page links back with "Subtask of ...".
- **Orphans**: a subtask whose parent folder does not exist is shown as a normal row with an `orphan` badge.

The built-in Markdown renderer supports headings, paragraphs, lists (one nesting level), checkboxes, tables, fenced code, inline code, bold, italic, links (http/https/relative only) and horizontal rules. A relative link to a `.md` file in the same task folder (`NOTES.md`, `./NOTES.md`) opens it in the dashboard. All file content is HTML-escaped.

## Configuration

Set in `.env` (see `.env.example`).

| Key | Default | Description |
|---|---|---|
| `CONTAINER_NAME` | `tasks-dashboard` | Container name, also the hostname on the Docker networks |
| `TASKS_DIR` | `./example/tasks` | Host path of the tasks folder, mounted read-only at `/tasks` |
| `BIND_ADDR` | `127.0.0.1` | Host address the port is published on. `127.0.0.1` = local machine only; `0.0.0.0` = all interfaces |
| `HOST_PORT` | `8080` | Port on the host |
| `APP_PORT` | `80` | Port the app listens on inside the container |

## Optional: reverse-proxy network

The external `proxy-network` in `docker-compose.yml` is the author's own setup: a reverse proxy such as nginx on that network reaches the container as `tasks-dashboard:80`. It is not required. Either:

- create it: `docker network create proxy-network`, or
- remove the `proxy-network` entry from the service's `networks` list and the `proxy-network` block under `networks:` in `docker-compose.yml`.

Then use http://localhost:8080. If you use your own proxy, point it at `tasks-dashboard:<APP_PORT>` on a network shared with the container.

## Running without Docker

    TASKS_DIR_IN=./example/tasks APP_PORT=8080 python3 app.py

## Pages

| Path | Content |
|---|---|
| `/` | Dashboard: latest open task as hero, other open tasks as a table (max 9), recently done list (5) |
| `/open`, `/done` | All open / done tasks as a table, 20 per page, `?page=N`; the done list has a Session column (click a session name to copy it) |
| `/task/<slug>` | Rendered `PLAN.md`, "Not done" sidebar with progress, other files in the folder (`.md` files are links) |
| `/task/<slug>/<file>.md` | Another `.md` file of the task folder, rendered (no subfolders or hidden files) |
| `/about` | About page |
| `/healthz` | Health check, returns `ok` (also used by the image `HEALTHCHECK`) |

## Updating

- Task plans are read fresh on every request; changes show up on the next page load (pages auto-refresh every 30 s).
- Changes to `app.py` need a rebuild: `docker compose up -d --build`.

## Limitations

- No tests, no auth, no search.
- `PLAN.md` files are read up to 2 MB.
- Every request parses the listed plans; fine for hundreds of tasks, not tuned beyond that.
