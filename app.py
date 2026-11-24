import html
import os
import re
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

TASKS_DIR = Path(os.environ.get("TASKS_DIR_IN", "/tasks"))
PORT = int(os.environ.get("APP_PORT", "8080"))
SLUG_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{6}-[A-Za-z0-9._-]+$")
MAX_READ = 2 * 1024 * 1024

CSS = """
:root{--bg:#f7f7f5;--fg:#1f2328;--muted:#656d76;--card:#fff;--line:#d8dce0;--accent:#2563eb;--ok:#1a7f37;--warn:#b54708;--warnbg:#fff4e0;--code:#eef0f2}
@media (prefers-color-scheme:dark){:root{--bg:#14161a;--fg:#e6e8eb;--muted:#9aa3ad;--card:#1c1f24;--line:#2d3239;--accent:#7aa7ff;--ok:#4ac26b;--warn:#f0b35a;--warnbg:#3a2a10;--code:#262a31}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
header,main{max-width:1100px;margin:0 auto;padding:0 16px}
header{padding-top:20px;padding-bottom:4px}
h1{font-size:1.5rem;margin:.2em 0}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:24px}
@media (max-width:760px){.cols{grid-template-columns:1fr}}
.cols h2{font-size:1.1rem;color:var(--muted);text-transform:uppercase;letter-spacing:.04em}
.card{display:block;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 14px;margin:0 0 12px;color:var(--fg)}
.card:hover{border-color:var(--accent);text-decoration:none}
.card .t{font-weight:600}
.card .d{color:var(--muted);font-size:.85rem}
.card ul{margin:.4em 0 .2em;padding-left:1.2em;color:var(--muted);font-size:.9rem}
.bar{height:5px;background:var(--line);border-radius:3px;margin-top:8px;overflow:hidden}
.bar i{display:block;height:100%;background:var(--ok)}
.prog{font-size:.8rem;color:var(--muted);margin-top:4px}
.badge{display:inline-block;font-size:.72rem;padding:1px 8px;border-radius:10px;border:1px solid var(--line);color:var(--muted);margin-left:6px;vertical-align:middle}
.badge.wait{background:var(--warnbg);color:var(--warn);border-color:var(--warn)}
.badge.done{color:var(--ok);border-color:var(--ok)}
.empty{color:var(--muted)}
.plan{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px 20px 16px;margin:12px 0}
.plan table{border-collapse:collapse;display:block;overflow-x:auto}
.plan th,.plan td{border:1px solid var(--line);padding:4px 10px;text-align:left}
.plan th{background:var(--code)}
.plan code{background:var(--code);padding:1px 5px;border-radius:4px;font-size:.9em}
.plan pre{background:var(--code);padding:10px 12px;border-radius:6px;overflow-x:auto}
.plan pre code{padding:0;background:none}
.plan hr{border:0;border-top:1px solid var(--line)}
.plan ul,.plan ol{padding-left:1.5em}
.plan li.cb{list-style:none;margin-left:-1.2em}
.files{color:var(--muted);font-size:.9rem}
footer{max-width:1100px;margin:24px auto;padding:0 16px;color:var(--muted);font-size:.8rem}
"""


def esc(s):
    return html.escape(s, quote=True)


def read_text(path):
    try:
        with open(path, "rb") as f:
            return f.read(MAX_READ).decode("utf-8", errors="replace")
    except OSError:
        return None


def safe_url(u):
    u = html.unescape(u).strip()
    if u.startswith("//"):
        return None
    m = re.match(r"^([A-Za-z][A-Za-z0-9+.-]*):", u)
    if m and m.group(1).lower() not in ("http", "https"):
        return None
    return u


def inline(text):
    stash = []

    def keep(s):
        stash.append(s)
        return "\x00%d\x00" % (len(stash) - 1)

    text = re.sub(r"`([^`]+)`", lambda m: keep("<code>%s</code>" % esc(m.group(1))), text)
    text = esc(text)

    def link(m):
        url = safe_url(m.group(2))
        label = m.group(1)
        if url is None:
            return label
        return keep('<a href="%s" rel="noopener noreferrer">%s</a>' % (esc(url), label))

    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, text)
    text = re.sub(r"\*\*(\S(?:.*?\S)?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![*\w])\*(\S(?:.*?\S)?)\*(?![*\w])", r"<em>\1</em>", text)
    for _ in range(3):
        text = re.sub(r"\x00(\d+)\x00", lambda m: stash[int(m.group(1))], text)
    return text


HEADING_RE = re.compile(r"^(#{1,4})\s+(.*?)(?:\s+#+)?\s*$")
HR_RE = re.compile(r"^\s*([-*_])(\s*\1){2,}\s*$")
LIST_RE = re.compile(r"^(\s*)([-*]|\d+[.)])\s+(.*)$")
SEP_RE = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")
FENCE_RE = re.compile(r"^\s*```")
CB_RE = re.compile(r"^\[([ xX])\]\s+(.*)$")


def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line)]


def is_block_start(lines, i):
    line = lines[i]
    if FENCE_RE.match(line) or HEADING_RE.match(line) or HR_RE.match(line) or LIST_RE.match(line):
        return True
    if "|" in line and i + 1 < len(lines) and SEP_RE.match(lines[i + 1]) and "|" in lines[i + 1] + line:
        return True
    return False


def render_item(text):
    m = CB_RE.match(text)
    if m:
        chk = " checked" if m.group(1) in "xX" else ""
        return '<li class="cb"><input type="checkbox" disabled%s> %s' % (chk, inline(m.group(2)))
    return "<li>" + inline(text)


def render_list(items):
    out = []
    base = items[0][0]
    tag = "ol" if items[0][1] else "ul"
    out.append("<%s>" % tag)
    open_li = False
    sub = []

    def flush_sub():
        nonlocal sub
        if sub:
            stag = "ol" if sub[0][1] else "ul"
            out.append("<%s>" % stag)
            for _, _, t in sub:
                out.append(render_item(t) + "</li>")
            out.append("</%s>" % stag)
            sub = []

    for indent, ordered, text in items:
        if indent > base and open_li:
            sub.append((indent, ordered, text))
            continue
        flush_sub()
        if open_li:
            out.append("</li>")
        out.append(render_item(text))
        open_li = True
    flush_sub()
    if open_li:
        out.append("</li>")
    out.append("</%s>" % tag)
    return "\n".join(out)


def render_md(src):
    lines = src.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if FENCE_RE.match(line):
            i += 1
            buf = []
            while i < n and not FENCE_RE.match(lines[i]):
                buf.append(lines[i])
                i += 1
            i += 1
            out.append("<pre><code>%s</code></pre>" % esc("\n".join(buf)))
            continue
        m = HEADING_RE.match(line)
        if m:
            lvl = len(m.group(1))
            out.append("<h%d>%s</h%d>" % (lvl, inline(m.group(2)), lvl))
            i += 1
            continue
        if HR_RE.match(line):
            out.append("<hr>")
            i += 1
            continue
        if "|" in line and i + 1 < n and SEP_RE.match(lines[i + 1]) and "|" in lines[i + 1] + line:
            head = split_row(line)
            i += 2
            rows = []
            while i < n and lines[i].strip() and "|" in lines[i]:
                rows.append(split_row(lines[i]))
                i += 1
            t = ["<table><thead><tr>"]
            t += ["<th>%s</th>" % inline(c) for c in head]
            t.append("</tr></thead><tbody>")
            for r in rows:
                t.append("<tr>")
                for k in range(len(head)):
                    t.append("<td>%s</td>" % inline(r[k] if k < len(r) else ""))
                t.append("</tr>")
            t.append("</tbody></table>")
            out.append("".join(t))
            continue
        m = LIST_RE.match(line)
        if m:
            items = []
            while i < n:
                lm = LIST_RE.match(lines[i])
                if lm:
                    ind = len(lm.group(1).expandtabs(4))
                    items.append([ind, lm.group(2)[0].isdigit(), lm.group(3)])
                    i += 1
                elif not lines[i].strip():
                    j = i
                    while j < n and not lines[j].strip():
                        j += 1
                    if j < n and LIST_RE.match(lines[j]):
                        i = j
                    else:
                        break
                elif lines[i][0] in " \t" and not FENCE_RE.match(lines[i]):
                    items[-1][2] += " " + lines[i].strip()
                    i += 1
                else:
                    break
            out.append(render_list([tuple(x) for x in items]))
            continue
        buf = [line.strip()]
        i += 1
        while i < n and lines[i].strip() and not is_block_start(lines, i):
            buf.append(lines[i].strip())
            i += 1
        out.append("<p>%s</p>" % inline(" ".join(buf)))
    return "\n".join(out)


def analyze(src, slug):
    lines = src.replace("\r\n", "\n").split("\n")
    title = None
    done = total = 0
    in_fence = False
    status_col = None
    projects = []
    in_projects = False
    for idx, line in enumerate(lines):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        hm = HEADING_RE.match(line)
        if hm:
            if title is None and len(hm.group(1)) == 1:
                title = hm.group(2)
            in_projects = hm.group(2).strip().lower() == "projects touched"
            status_col = None
            continue
        if line.strip().lower().startswith("projects:") and not projects:
            projects = [p.strip() for p in line.split(":", 1)[1].split(",") if p.strip()]
            continue
        lm = LIST_RE.match(line)
        if lm:
            cm = CB_RE.match(lm.group(3))
            if cm:
                total += 1
                if cm.group(1) in "xX":
                    done += 1
            elif in_projects and not lm.group(1):
                projects.append(lm.group(3).strip())
            continue
        if "|" in line:
            if status_col is None and idx + 1 < len(lines) and SEP_RE.match(lines[idx + 1]):
                cells = [c.lower() for c in split_row(line)]
                if "status" in cells:
                    status_col = cells.index("status")
                continue
            if status_col is not None and not SEP_RE.match(line):
                cells = split_row(line)
                if status_col < len(cells):
                    total += 1
                    if cells[status_col].strip().lower() == "done":
                        done += 1
        else:
            status_col = None
    return {
        "title": title or slug,
        "done": done,
        "total": total,
        "projects": projects,
        "waiting": "waiting on user" in src.lower(),
    }


def fmt_date(slug):
    try:
        return datetime.strptime(slug[:17], "%Y-%m-%d-%H%M%S").strftime("%Y-%m-%d %H:%M")
    except ValueError:
        return ""


def list_dir(base):
    res = []
    try:
        for p in base.iterdir():
            if SLUG_RE.match(p.name) and p.is_dir() and not p.is_symlink():
                res.append(p.name)
    except OSError:
        pass
    return sorted(res, reverse=True)


def find_task(slug):
    if not SLUG_RE.match(slug):
        return None
    for status, base in (("open", TASKS_DIR), ("done", TASKS_DIR / "done")):
        p = base / slug
        if p.is_dir() and not p.is_symlink():
            return status, p
    return None


def page(title, body, refresh=False):
    meta = '<meta http-equiv="refresh" content="30">' if refresh else ""
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">%s'
        "<title>%s</title><style>%s</style></head><body>%s</body></html>"
        % (meta, esc(title), CSS, body)
    )


def card(slug, status):
    base = TASKS_DIR if status == "open" else TASKS_DIR / "done"
    src = read_text(base / slug / "PLAN.md") or ""
    a = analyze(src, slug)
    h = ['<a class="card" href="/task/%s">' % esc(slug)]
    h.append('<div class="t">%s' % esc(a["title"]))
    if status == "open" and a["waiting"]:
        h.append('<span class="badge wait">waiting on user</span>')
    h.append("</div>")
    h.append('<div class="d">%s</div>' % esc(fmt_date(slug)))
    if a["projects"]:
        h.append("<ul>%s</ul>" % "".join("<li>%s</li>" % inline(p) for p in a["projects"]))
    if a["total"]:
        pct = int(100 * a["done"] / a["total"])
        h.append('<div class="bar"><i style="width:%d%%"></i></div>' % pct)
        h.append('<div class="prog">%d/%d</div>' % (a["done"], a["total"]))
    h.append("</a>")
    return "".join(h)


def index_page():
    open_t = list_dir(TASKS_DIR)
    done_t = list_dir(TASKS_DIR / "done")
    cols = []
    for name, items, status in (("Open", open_t, "open"), ("Done", done_t, "done")):
        c = ["<section><h2>%s (%d)</h2>" % (name, len(items))]
        if items:
            c += [card(s, status) for s in items]
        else:
            c.append('<p class="empty">Nothing here.</p>')
        c.append("</section>")
        cols.append("".join(c))
    body = '<header><h1>Tasks</h1></header><main><div class="cols">%s</div></main>' % "".join(cols)
    return page("Tasks", body, refresh=True)


def task_page(slug):
    found = find_task(slug)
    if not found:
        return None
    status, folder = found
    src = read_text(folder / "PLAN.md")
    a = analyze(src or "", slug)
    badge = '<span class="badge%s">%s</span>' % (" done" if status == "done" else "", "Done" if status == "done" else "Open")
    h = ['<header><a href="/">&larr; All tasks</a><h1>%s %s</h1>' % (esc(a["title"]), badge)]
    h.append('<div class="files">%s &middot; %s</div></header><main>' % (esc(slug), esc(fmt_date(slug))))
    if src is None:
        h.append('<p class="empty">No PLAN.md in this folder.</p>')
    else:
        h.append('<div class="plan">%s</div>' % render_md(src))
    try:
        others = sorted(p.name for p in folder.iterdir() if p.name != "PLAN.md")
    except OSError:
        others = []
    if others:
        h.append('<div class="files"><strong>Other files</strong><ul>%s</ul></div>' % "".join("<li>%s</li>" % esc(n) for n in others))
    h.append("</main>")
    return page(a["title"], "".join(h))


class Handler(BaseHTTPRequestHandler):
    server_version = "tasks-dashboard"

    def send(self, code, body, ctype="text/html; charset=utf-8", head=False):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        if not head:
            self.wfile.write(data)

    def handle_req(self, head):
        path = unquote(urlsplit(self.path).path)
        if path == "/healthz":
            return self.send(200, "ok", "text/plain; charset=utf-8", head)
        if path == "/":
            return self.send(200, index_page(), head=head)
        if path.startswith("/task/"):
            out = task_page(path[len("/task/"):])
            if out is not None:
                return self.send(200, out, head=head)
        self.send(404, page("Not found", '<main><h1>404</h1><p><a href="/">Back</a></p></main>'), head=head)

    def do_GET(self):
        self.handle_req(False)

    def do_HEAD(self):
        self.handle_req(True)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
