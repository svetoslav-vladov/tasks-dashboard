# Changelog

## 0.9.2 - 2026-12-30
- Relative links in a PLAN.md to another `.md` file in the same task folder open it at `/task/<slug>/<file>.md` instead of returning 404; links in that file work the same way.
- "Other files" on the task page links the `.md` files.

## 0.9.1 - 2026-12-11
- README: new "Modes" section explaining where interactive, normal and autonomous come from (orchestrator workflow) and that the dashboard only shows them as labels; notes that `Roadmap:`, `Claimed:` and `Started:`/`Finished:` lines are not parsed.
- Autonomous example plan uses Opus as orchestrator model.

## 0.9.0 - 2026-11-24
- Dashboard table width fix: compact table that no longer overflows the page.
- Table cells show the value only (no field label), model names are shortened (`Sonnet 5.5` instead of the full id), columns are separated.
- Subtask groups: a folder `<parent folder>__<step>-<slug>` is grouped under its parent with an "N subtasks" counter and progress; the parent page lists its subtasks, a subtask page links back; a done subtask of an open parent stays in the done list with a `subtask` badge; subtasks without a parent show an `orphan` badge.
- README and About page describe subtasks.

## 0.8.0 - 2026-11-24
- Type and Mode header lines of a PLAN.md are read and shown as badges and table columns.
- Mode badge shows the first word (interactive, normal, autonomous); autonomous is highlighted.
- Hero, open tasks list and task page header show the new fields; old plans show `–`.
- Example tasks updated with Type and Mode lines; README and About page describe them.

## 0.7.1 - 2026-11-24
- Done list: session name moved from under the task title to its own Session column.
- Session names are click-to-copy everywhere (tiny inline script, no external assets).

## 0.7.0 - 2026-11-24
- README rewritten to be generic: quick start, own tasks, PLAN.md format, configuration, optional reverse-proxy network, running without Docker; setup-specific text removed.
- Example tasks in `example/tasks` (2 open, 1 done).
- About page at `/about`.
- Host port mapping in docker-compose.yml with `BIND_ADDR` (default 127.0.0.1) and `HOST_PORT` (default 8080).
- `.env.example` points to the example data.

## 0.6.5 - 2026-11-24
- Hero cap: title on top, Latest open badge + date on a line under it.

## 0.6.4 - 2026-11-24
- Hero cap: Latest open badge and date on the left, then the title.

## 0.6.3 - 2026-11-24
- Hero: title moved into a full-width cap bar across the whole box (title, Latest open badge, date), body and progress panel below.

## 0.6.2 - 2026-11-24
- Hero: task title is now the head of the box; badge + date line below it.

## 0.6.1 - 2026-11-24
- Calmer hero: header is only the Latest open badge + date, larger title; projects and model as one muted line; not-done items as a quiet two-column dot list (max 4); waiting note moved to the progress panel; no pills or chips in the hero.

## 0.6.0 - 2026-11-24
- Plan fields: `Model:` and `Session name:` lines are parsed and shown as violet (model) and teal (session) pills: field strip on the task page, model pill in the hero, Model column in task tables (session under the title in done tables), session name in Recently done.

## 0.5.1 - 2026-11-24
- Empty state: hero shows "All clear / No open tasks" with a link to the last finished task; "Other open" section hidden when there are no other open tasks.

## 0.5.0 - 2026-11-24
- Hero restyle: accent top border and label pill, title + chips + pending pills on the left, progress panel on the right (big percentage, "x of y done", bar, Open task link); stacks under 600px.

## 0.4.2 - 2026-11-24
- README rewritten: access (internal, no auth, gateway restricted to local/VPN IPs), requirements, setup, config table, updating, pages, parsing rules, limitations.

## 0.4.1 - 2026-11-24
- Compact hero (about half height): label+date line, projects/progress/link on one row, pending items as wrapping pills.

## 0.4.0 - 2026-11-24
- /open and /done list pages use the same compact table as the dashboard (full page width); old card view removed.

## 0.3.2 - 2026-11-24
- Dashboard: Recently done sidebar now spans beside both the hero and the other-open table.

## 0.3.1 - 2026-11-24
- Hero tint uses a fixed --accentbg colour instead of color-mix() (works in older browsers).

## 0.3.0 - 2026-11-24
- New dashboard layout: hero with the newest open task (progress, projects, first pending items), a compact "Other open" table, and a "Recently done" sidebar list (5 newest). Stacks below 900px.

## 0.2.0 - 2026-11-24
- Top menu on every page (Dashboard, Open, Done with counts).
- Dashboard shows the 10 newest per column with "View all" links; new paginated `/open` and `/done` lists (20 per page, `?page=N`).
- Task view: sticky "Not done" sidebar (unchecked items and non-done table rows with status tags) next to the plan, with progress bar.
- A table status starting with "done" now counts as done in progress counts.

## 0.1.1 - 2026-11-24
- Listen on port 80 inside the container (gateway uses http://tasks-dashboard:80); README shows the gateway backend instead of exec tests.

## 0.1.0 - 2026-11-24
- Initial version: open/done columns, progress, waiting-on-user badge, PLAN.md viewer with mini markdown renderer, healthz.
