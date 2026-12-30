import html
import os
import re
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlsplit

TASKS_DIR = Path(os.environ.get("TASKS_DIR_IN", "/tasks"))
PORT = int(os.environ.get("APP_PORT", "80"))
SLUG_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{6}-[A-Za-z0-9._-]+$")
MAX_READ = 2 * 1024 * 1024
PER_PAGE = 20
DASH_N = 10

CSS = """
:root{--bg:#f7f7f5;--fg:#1f2328;--muted:#656d76;--card:#fff;--line:#d8dce0;--accent:#2563eb;--ok:#1a7f37;--warn:#b54708;--warnbg:#fff4e0;--code:#eef0f2;--accentbg:#eef3fe;--model:#6d28d9;--modelbg:#f3edff;--sess:#0f766e;--sessbg:#e6f6f4}
@media (prefers-color-scheme:dark){:root{--bg:#14161a;--fg:#e6e8eb;--muted:#9aa3ad;--card:#1c1f24;--line:#2d3239;--accent:#7aa7ff;--ok:#4ac26b;--warn:#f0b35a;--warnbg:#3a2a10;--code:#262a31;--accentbg:#1a2333;--model:#b69cff;--modelbg:#2a2140;--sess:#5eead4;--sessbg:#12302d}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
header,main{max-width:1100px;margin:0 auto;padding:0 16px}
header{padding-top:20px;padding-bottom:4px}
h1{font-size:1.5rem;margin:.2em 0}
.hero{display:grid;grid-template-columns:minmax(0,1fr) 170px;background:var(--card);border:1px solid var(--line);border-radius:10px;margin:12px 0 16px;box-shadow:0 1px 3px rgba(0,0,0,.06);overflow:hidden}
.hero .hm{padding:14px 20px;min-width:0}
.hero.empty-h{grid-template-columns:1fr;background:var(--card)}
.hero.empty-h p.last{margin:0;font-size:.88rem;color:var(--muted)}
.hero.empty-h .lbl{background:var(--ok)}
.hero .hc{grid-column:1/-1;display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;padding:12px 20px;background:linear-gradient(90deg,var(--accentbg),var(--card));border-bottom:1px solid var(--line);border-top:3px solid var(--accent)}
.hero.empty-h .hc{border-top-color:var(--ok)}
.hero .lbl{font-size:.66rem;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:var(--bg);background:var(--accent);padding:2px 8px;border-radius:4px}
.hero .d{font-size:.8rem;color:var(--muted);font-variant-numeric:tabular-nums}
.hero .mdl{color:var(--model)}
.hero .mdl::before{content:"";display:inline-block;width:7px;height:7px;border-radius:50%;background:var(--model);margin-right:5px;vertical-align:1px}
.hero h2{flex:1 1 100%;min-width:0;font-size:1.45rem;line-height:1.2;margin:0;font-weight:700;letter-spacing:-.01em}
.hero h2 a{color:var(--fg)}
.hero h2 a:hover{color:var(--accent);text-decoration:none}
.hero .prj{font-size:.82rem;color:var(--muted)}
.hero .nx{margin-top:10px;padding-top:8px;border-top:1px solid var(--line)}
.hero .nx ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:3px 18px}
.hero .nx li{font-size:.85rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hero .nx li::before{content:"";display:inline-block;width:6px;height:6px;border-radius:50%;background:var(--line);margin-right:7px;vertical-align:1px}
.hero .nx li.w::before{background:var(--warn)}
.hero .nx li .s{color:var(--muted);font-size:.78rem}
.hero .nx .more{font-size:.78rem;color:var(--muted);margin:4px 0 0}
.hero .hs{display:flex;flex-direction:column;justify-content:center;align-items:flex-start;gap:4px;padding:14px 18px;border-left:1px solid var(--line);color:var(--fg);background:var(--card)}
.hero .hs:hover{background:var(--accentbg);text-decoration:none}
.hero .wt{font-size:.75rem;font-weight:600;color:var(--warn)}
.hero .pct{font-size:1.9rem;font-weight:700;line-height:1;color:var(--fg);font-variant-numeric:tabular-nums}
.hero .pf{font-size:.78rem;color:var(--muted)}
.hero .hs .bar{display:block;width:100%;height:6px;margin:4px 0 6px}
.hero .go{font-size:.85rem;font-weight:600;color:var(--accent)}
@media (max-width:600px){.hero{grid-template-columns:1fr}.hero .hs{border-left:0;border-top:1px solid var(--line);flex-direction:row;flex-wrap:wrap;align-items:center;gap:6px 12px}.hero .hs .bar{flex:1 1 100px;width:auto;margin:0}.hero .nx ul{grid-template-columns:1fr}}
.chip{display:inline-block;font-size:.78rem;padding:1px 10px;border-radius:10px;background:var(--card);border:1px solid var(--line);color:var(--muted)}
.dash{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:24px;align-items:start}
@media (max-width:900px){.dash{grid-template-columns:minmax(0,1fr)}}
.dash>aside{margin-top:12px}
.dash section:not(.hero)>h2,.dash aside>h2{font-size:1.1rem;color:var(--muted);text-transform:uppercase;letter-spacing:.04em;margin:.4em 0 .5em}
table.ot{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:8px;overflow:hidden}
table.ot th{text-align:left;font-size:.75rem;color:var(--muted);text-transform:uppercase;letter-spacing:.04em;padding:6px 10px;border-bottom:1px solid var(--line)}
table.ot td{padding:5px 10px;border-bottom:1px solid var(--line);font-size:.9rem;vertical-align:middle}
table.ot tr:last-child td{border-bottom:0}
table.ot td+td,table.ot th+th{border-left:1px solid var(--line)}
.dash .mainc{min-width:0}
.tw{overflow-x:auto;max-width:100%}
.tm-in{display:inline-flex;flex-wrap:wrap;gap:2px 4px;margin-left:4px;vertical-align:middle}
table.ot tbody tr:hover{background:var(--code)}
table.ot td.dt{color:var(--muted);white-space:nowrap}
table.ot td.pg{white-space:nowrap;color:var(--muted);font-size:.8rem}
table.ot td.st{width:1%;white-space:nowrap}
table.ot .bar{display:inline-block;width:80px;height:5px;margin:0 6px 0 0;vertical-align:middle}
table.ot .badge{margin-left:0}
.dash ul.rd{margin:0 0 10px;padding-left:1.2em;list-style:disc}
.dash ul.rd li{margin:0 0 6px}
.dash ul.rd small{color:var(--muted);font-size:.8rem;margin-left:4px}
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
nav.top{background:var(--card);border-bottom:1px solid var(--line)}
nav.top .in{max-width:1100px;margin:0 auto;padding:0 16px;display:flex;gap:4px;flex-wrap:wrap}
nav.top a{color:var(--muted);padding:10px 12px;border-bottom:2px solid transparent;font-size:.95rem}
nav.top a:hover{color:var(--fg);text-decoration:none}
nav.top a.on{color:var(--accent);border-bottom-color:var(--accent);font-weight:600}
.more{margin:0 0 12px}
.list{max-width:760px}
.pager{display:flex;flex-wrap:wrap;gap:6px;margin:16px 0 4px}
.pager a,.pager span{min-width:34px;text-align:center;padding:4px 10px;border:1px solid var(--line);border-radius:6px;background:var(--card)}
.pager a:hover{border-color:var(--accent);text-decoration:none}
.pager .cur{background:var(--accent);border-color:var(--accent);color:var(--card);font-weight:600}
.pager .dis{color:var(--muted);opacity:.5}
.range{color:var(--muted);font-size:.85rem;margin:4px 0 16px}
.tv{display:grid;grid-template-columns:minmax(0,1fr) 320px;gap:20px;align-items:start}
.tv .plan{grid-column:1;grid-row:1}
.tv .side{grid-column:2;grid-row:1;position:sticky;top:12px;max-height:calc(100vh - 24px);overflow-y:auto;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 14px;margin:12px 0}
@media (max-width:900px){.tv{grid-template-columns:minmax(0,1fr)}.tv .plan,.tv .side{grid-column:1}.tv .side{grid-row:1;position:static;max-height:none}.tv .plan{grid-row:2;margin-top:0}}
.side h2{font-size:1rem;margin:.6em 0 .3em}
.side h2.allok{color:var(--ok)}
.side h3{font-size:.8rem;color:var(--muted);text-transform:uppercase;letter-spacing:.04em;margin:.9em 0 .3em}
.side ul.nd{list-style:none;margin:0;padding:0}
.side ul.nd li{background:var(--warnbg);border-left:3px solid var(--warn);border-radius:4px;padding:4px 8px;margin:0 0 6px;font-size:.9rem}
.tag{display:inline-block;font-size:.7rem;padding:0 7px;border-radius:10px;border:1px solid var(--line);color:var(--muted);vertical-align:middle;white-space:nowrap}
.tag.wait{color:var(--warn);border-color:var(--warn);font-weight:600}
.files{color:var(--muted);font-size:.9rem}
.fld{display:inline-flex;align-items:stretch;max-width:100%;font-size:.78rem;line-height:1.4;border-radius:6px;border:1px solid currentColor;overflow:hidden;vertical-align:middle}
.fld b{flex:none;white-space:nowrap;text-transform:uppercase;letter-spacing:.05em;font-size:.68em;font-weight:800;padding:2px 7px;display:inline-flex;align-items:center;background:rgba(127,127,127,.18)}
.fld span.v{padding:2px 8px;font-weight:500;min-width:0;max-width:260px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.fld.model{color:var(--model);background:var(--modelbg)}
.fld.sess{color:var(--sess);background:var(--sessbg)}
.fld.typ{color:var(--fg);background:var(--code)}
.fld.mode{color:var(--muted);background:var(--code)}
.fld.mode.auto{color:var(--warn);background:var(--warnbg)}
.hero .tm .fld{margin-right:4px}
@media (max-width:600px){table.ot .tm{display:none}}
.fld.lg{font-size:.9rem;border-radius:8px}
.fld.lg b{padding:4px 10px}
.fld.lg span.v{padding:4px 12px;max-width:520px}
.fld.none{color:var(--muted);background:none;border-style:dashed;font-weight:400}
.fld.sm{font-size:.72rem}
button.fld{font-family:inherit;margin:0;padding:0;text-align:left;cursor:pointer}
button.fld:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
button.fld.copied{opacity:.7}
.fields{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 2px}
.dim{color:var(--muted)}
.rd .fld{margin-top:2px}
table.ot td .fld{max-width:200px}
table.ot td .fld span.v{max-width:150px}
table.ot td .sub{display:block;margin-top:2px}
footer{max-width:1100px;margin:24px auto;padding:0 16px;color:var(--muted);font-size:.8rem}
details.subs{font-size:.82rem;margin:4px 0}
details.subs summary{color:var(--muted);cursor:pointer}
details.subs ul{margin:4px 0 2px;padding-left:18px}
details.subs li{margin:2px 0}
details.subs .badge{font-size:.68rem;margin:0 4px 0 2px}
tr.subrow td{padding:2px 10px 4px;background:var(--bg)}
table.ot tbody tr.subrow:hover{background:var(--bg)}
.badge.sub{color:var(--model);border-color:var(--model)}
.badge.orph{color:var(--warn);border-color:var(--warn)}
.hero .hsub{grid-column:1/-1;padding:8px 20px 12px;border-top:1px solid var(--line)}
.hero .hsub details.subs{margin:0}
.dash ul.rd details.subs{margin:2px 0 0}
.subof{color:var(--muted);font-size:.85rem}
.subblk h2{font-size:1rem;margin:.6em 0 .3em}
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


def is_md_name(name):
    if name.startswith(".") or not name.lower().endswith(".md") or any(c in name for c in "/\\\0"):
        return False
    try:
        name.encode("utf-8")
    except UnicodeError:
        return False
    return True


def md_file(folder, name):
    # path of a servable .md file sitting directly in the task folder, else None
    if not is_md_name(name):
        return None
    p = folder / name
    try:
        if p.is_file() and p.resolve().parent == folder.resolve():
            return p
    except (OSError, ValueError, RuntimeError):
        pass
    return None


def task_url(url, slug):
    # relative link to a .md file of the task -> dashboard URL, anything else unchanged
    path, sep, frag = url.partition("#")
    if path.startswith("./"):
        path = path[2:]
    if ":" in path or "/" in path:
        return url
    name = unquote(path)
    if not is_md_name(name):
        return url
    tail = "" if name == "PLAN.md" else "/" + quote(name)
    return "/task/%s%s%s%s" % (quote(slug), tail, sep, frag)


def inline(text, slug=None):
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
        if slug:
            url = task_url(url, slug)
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
MODEL_RE = re.compile(r"^\s*Model\s*:\s*(.+)$", re.I)
SESSION_RE = re.compile(r"^\s*Session(?:\s+name)?\s*:\s*(.+)$", re.I)
TYPE_RE = re.compile(r"^\s*Type\s*:\s*(.+)$", re.I)
MODE_RE = re.compile(r"^\s*Mode\s*:\s*(.+)$", re.I)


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


def render_item(text, slug=None):
    m = CB_RE.match(text)
    if m:
        chk = " checked" if m.group(1) in "xX" else ""
        return '<li class="cb"><input type="checkbox" disabled%s> %s' % (chk, inline(m.group(2), slug))
    return "<li>" + inline(text, slug)


def render_list(items, slug=None):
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
                out.append(render_item(t, slug) + "</li>")
            out.append("</%s>" % stag)
            sub = []

    for indent, ordered, text in items:
        if indent > base and open_li:
            sub.append((indent, ordered, text))
            continue
        flush_sub()
        if open_li:
            out.append("</li>")
        out.append(render_item(text, slug))
        open_li = True
    flush_sub()
    if open_li:
        out.append("</li>")
    out.append("</%s>" % tag)
    return "\n".join(out)


def render_md(src, slug=None):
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
            out.append("<h%d>%s</h%d>" % (lvl, inline(m.group(2), slug), lvl))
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
            t += ["<th>%s</th>" % inline(c, slug) for c in head]
            t.append("</tr></thead><tbody>")
            for r in rows:
                t.append("<tr>")
                for k in range(len(head)):
                    t.append("<td>%s</td>" % inline(r[k] if k < len(r) else "", slug))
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
            out.append(render_list([tuple(x) for x in items], slug))
            continue
        buf = [line.strip()]
        i += 1
        while i < n and lines[i].strip() and not is_block_start(lines, i):
            buf.append(lines[i].strip())
            i += 1
        out.append("<p>%s</p>" % inline(" ".join(buf), slug))
    return "\n".join(out)


def is_done_status(s):
    return s.strip().lower().startswith("done")


def analyze(src, slug):
    lines = src.replace("\r\n", "\n").split("\n")
    title = None
    done = total = 0
    in_fence = False
    status_col = None
    head = []
    projects = []
    in_projects = False
    section = ""
    pending = []
    model = None
    session = None
    ttype = None
    mode = None
    for idx, line in enumerate(lines):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        hm = HEADING_RE.match(line)
        if hm:
            lvl = len(hm.group(1))
            if title is None and lvl == 1:
                title = hm.group(2)
            if lvl <= 2:
                section = hm.group(2) if lvl == 2 else ""
            in_projects = hm.group(2).strip().lower() == "projects touched"
            status_col = None
            continue
        if "|" not in line and not LIST_RE.match(line):
            mm = MODEL_RE.match(line) if model is None else None
            if mm:
                model = mm.group(1).strip()[:300]
                continue
            sm = SESSION_RE.match(line) if session is None else None
            if sm:
                session = sm.group(1).strip()[:300]
                continue
            tm = TYPE_RE.match(line) if ttype is None else None
            if tm:
                ttype = tm.group(1).strip()[:300]
                continue
            om = MODE_RE.match(line) if mode is None else None
            if om:
                mode = om.group(1).strip()[:300]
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
                else:
                    pending.append({"section": section, "text": cm.group(2), "status": None})
            elif in_projects and not lm.group(1):
                projects.append(lm.group(3).strip())
            continue
        if "|" in line:
            if status_col is None and idx + 1 < len(lines) and SEP_RE.match(lines[idx + 1]):
                head = [c.lower() for c in split_row(line)]
                if "status" in head:
                    status_col = head.index("status")
                continue
            if status_col is not None and not SEP_RE.match(line):
                cells = split_row(line)
                if status_col < len(cells):
                    total += 1
                    if is_done_status(cells[status_col]):
                        done += 1
                    else:
                        pending.append({
                            "section": section,
                            "text": row_main_text(head, cells, status_col),
                            "status": cells[status_col].strip(),
                        })
        else:
            status_col = None
    return {
        "title": title or slug,
        "done": done,
        "total": total,
        "projects": projects,
        "pending": pending,
        "model": model or None,
        "session": session or None,
        "type": ttype or None,
        "mode": mode or None,
        "waiting": "waiting on user" in src.lower(),
    }


def row_main_text(head, cells, status_col):
    if "step" in head and head.index("step") < len(cells) and cells[head.index("step")].strip():
        return cells[head.index("step")].strip()
    for k, c in enumerate(cells):
        if k == status_col or not c.strip():
            continue
        if k < len(head) and head[k] in ("#", "no", "no."):
            continue
        return c.strip()
    for k, c in enumerate(cells):
        if k != status_col and c.strip():
            return c.strip()
    return "(untitled)"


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


COPY_JS = """
document.addEventListener('click',function(e){
var b=e.target.closest('[data-copy]');if(!b)return;
e.preventDefault();e.stopPropagation();
var t=b.getAttribute('data-copy');
function done(){var v=b.querySelector('.v');if(!v||b.dataset.busy)return;
b.dataset.busy='1';var o=v.textContent;v.textContent='Copied';b.classList.add('copied');
setTimeout(function(){v.textContent=o;b.classList.remove('copied');delete b.dataset.busy},1200)}
function fb(){var x=document.createElement('textarea');x.value=t;x.style.position='fixed';x.style.opacity='0';
document.body.appendChild(x);x.select();try{document.execCommand('copy');done()}catch(_){}document.body.removeChild(x)}
if(window.isSecureContext&&navigator.clipboard){navigator.clipboard.writeText(t).then(done,fb)}else{fb()}
});
"""


def page(title, body, refresh=False):
    meta = '<meta http-equiv="refresh" content="30">' if refresh else ""
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">%s'
        "<title>%s</title><style>%s</style></head><body>%s<script>%s</script></body></html>"
        % (meta, esc(title), CSS, body, COPY_JS)
    )


def is_subtask(slug):
    return "__" in slug


def parent_of(slug):
    return slug.split("__", 1)[0] if "__" in slug else None


def group_tasks(open_t, done_t):
    # -> open_rows, done_rows, subs (parent -> [(slug, status)]), tags (slug -> "subtask"/"orphan")
    known = set(open_t) | set(done_t)
    open_set = set(open_t)
    subs = {}
    for slug, st in [(s, "open") for s in open_t] + [(s, "done") for s in done_t]:
        p = parent_of(slug)
        if p in known:
            subs.setdefault(p, []).append((slug, st))
    for p in subs:
        subs[p].sort()
    tags = {}
    open_rows = []
    for s in open_t:
        p = parent_of(s)
        if p is None:
            open_rows.append(s)
        elif p not in known:
            tags[s] = "orphan"
            open_rows.append(s)
    done_rows = []
    for s in done_t:
        p = parent_of(s)
        if p is None:
            done_rows.append(s)
        elif p not in known:
            tags[s] = "orphan"
            done_rows.append(s)
        elif p in open_set:
            tags[s] = "subtask"
            done_rows.append(s)
    return open_rows, done_rows, subs, tags


def nav(active):
    open_rows, done_rows = group_tasks(list_dir(TASKS_DIR), list_dir(TASKS_DIR / "done"))[:2]
    n_open = len(open_rows)
    n_done = len(done_rows)
    items = (
        ("dashboard", "/", "Dashboard"),
        ("open", "/open", "Open (%d)" % n_open),
        ("done", "/done", "Done (%d)" % n_done),
        ("about", "/about", "About"),
    )
    links = "".join(
        '<a href="%s"%s>%s</a>' % (href, ' class="on" aria-current="page"' if key == active else "", esc(label))
        for key, href, label in items
    )
    return '<nav class="top"><div class="in">%s</div></nav>' % links



FIELDS = {
    "model": ("model", "Model"),
    "session": ("sess", "Session name"),
    "type": ("typ", "Type"),
    "mode": ("mode", "Mode"),
}


def short_model(value):
    # "Sonnet 5.5 (claude-sonnet-5-5)" -> "Sonnet 5.5"; several models: shorten each
    return re.sub(r"\s*\([^()]*\)\s*(?=$|,|→)", "", value).strip() or value


def field_pill(which, value, extra="", bare=False):
    cls, label = FIELDS[which]
    full = value
    if bare and which == "model":
        value = short_model(value)
    if which in ("type", "mode"):
        value = value.lower()
        if which == "mode":
            value = (value.split() or [value])[0]
            if value == "autonomous":
                extra = " auto" + extra
    lab = "" if bare else "<b>%s</b>" % esc(label if extra != " sm" else label.split()[0])
    if which == "session":
        return '<button type="button" class="fld %s%s copy" data-copy="%s" title="%s">%s<span class="v">%s</span></button>' % (
            cls, extra, esc(value), esc(label + ": " + value + " (click to copy)"), lab, esc(value))
    return '<span class="fld %s%s" title="%s">%s<span class="v">%s</span></span>' % (
        cls, extra, esc(label + ": " + full), lab, esc(value))


def fields_html(a, which=("model", "session"), extra=""):
    return "".join(field_pill(w, a[w], extra) for w in which if a.get(w))


def load(slug, status):
    base = TASKS_DIR if status == "open" else TASKS_DIR / "done"
    return analyze(read_text(base / slug / "PLAN.md") or "", slug)


def subs_html(items, open_=False):
    nd = sum(1 for _, st in items if st == "done")
    h = ['<details class="subs"%s><summary>%d subtask%s &middot; %d done</summary><ul>'
         % (" open" if open_ else "", len(items), "" if len(items) == 1 else "s", nd)]
    for slug, st in items:
        a = load(slug, st)
        t = a["title"]
        label = (t.rsplit("›", 1)[-1].strip() if "›" in t else "") or slug.split("__", 1)[1] or slug
        if st == "done":
            pill = '<span class="badge done">done</span>'
        else:
            pill = '<span class="badge">open</span>' + ('<span class="badge wait">waiting</span>' if a["waiting"] else "")
        prog = "%d/%d" % (a["done"], a["total"]) if a["total"] else "&ndash;"
        h.append('<li><a href="/task/%s">%s</a> %s <span class="dim">%s</span></li>' % (esc(slug), esc(label), pill, prog))
    h.append("</ul></details>")
    return "".join(h)


def tag_html(tags, slug):
    t = (tags or {}).get(slug)
    return ' <span class="badge %s">%s</span>' % ("sub" if t == "subtask" else "orph", t) if t else ""


def hero(slug, last_done=None, subs=None):
    if slug is None:
        h = ['<section class="hero empty-h"><div class="hc"><h2>No open tasks</h2><span class="lbl">All clear</span></div><div class="hm">']
        if last_done:
            d = load(last_done, "done")
            h.append('<p class="last">Last finished: <a href="/task/%s">%s</a> &middot; %s</p>'
                     % (esc(last_done), esc(d["title"]), esc(fmt_date(last_done))))
        h.append("</div></section>")
        return "".join(h)
    a = load(slug, "open")
    url = "/task/%s" % esc(slug)
    h = ['<section class="hero"><div class="hc"><h2><a href="%s">%s</a></h2>' % (url, esc(a["title"]))]
    h.append('<span class="lbl">Latest open</span><span class="d">%s</span></div><div class="hm">' % esc(fmt_date(slug)))
    sub = [inline(p, slug) for p in a["projects"]]
    if a["model"]:
        sub.append('<span class="mdl" title="Model: %s">%s</span>' % (esc(a["model"]), esc(a["model"])))
    tm = fields_html(a, ("type", "mode"), " sm")
    if tm:
        sub.append('<span class="tm">%s</span>' % tm)
    if sub:
        h.append('<div class="prj">%s</div>' % " &middot; ".join(sub))
    pend = a["pending"]
    if pend:
        h.append('<div class="nx"><ul>')
        for it in pend[:4]:
            st = it["status"] or ""
            cls = ' class="w"' if st.lower().startswith("waiting") else ""
            s = ' <span class="s">&middot; %s</span>' % esc(st) if st else ""
            h.append("<li%s>%s%s</li>" % (cls, inline(it["text"], slug), s))
        h.append("</ul>")
        if len(pend) > 4:
            h.append('<p class="more">+ %d more not done</p>' % (len(pend) - 4))
        h.append("</div>")
    h.append('</div><a class="hs" href="%s">' % url)
    if a["waiting"]:
        h.append('<span class="wt">Waiting on user</span>')
    if a["total"]:
        pct = int(100 * a["done"] / a["total"])
        h.append('<span class="pct">%d%%</span><span class="pf">%d of %d done</span>' % (pct, a["done"], a["total"]))
        h.append('<span class="bar"><i style="width:%d%%"></i></span>' % pct)
    else:
        h.append('<span class="pf">No steps tracked</span>')
    h.append('<span class="go">Open task &rarr;</span></a>')
    if subs and subs.get(slug):
        h.append('<div class="hsub">%s</div>' % subs_html(subs[slug]))
    h.append("</section>")
    return "".join(h)

def task_table(slugs, status, compact=False, subs=None, tags=None):
    done = status == "done"
    ncols = 5 + (0 if compact else 2) + (1 if done else 0)
    tmh = "" if compact else '<th class="tm">Type</th><th class="tm">Mode</th>'
    h = ['<div class="tw"><table class="ot"><thead><tr><th>Task</th><th>Model</th>%s%s<th>Date</th><th>Progress</th><th></th></tr></thead><tbody>' % (tmh, "<th>Session</th>" if done else "")]
    for slug in slugs:
        a = load(slug, status)
        if a["total"]:
            pct = int(100 * a["done"] / a["total"])
            prog = '<div class="bar"><i style="width:%d%%"></i></div>%d/%d' % (pct, a["done"], a["total"])
        else:
            prog = "&ndash;"
        badge = '<span class="badge wait">waiting</span>' if status == "open" and a["waiting"] else ""
        sess = ""
        if done:
            sess = "<td>%s</td>" % (field_pill("session", a["session"], " sm", True) if a["session"] else '<span class="dim">&ndash;</span>')
        mdl = field_pill("model", a["model"], " sm", True) if a["model"] else '<span class="dim">&ndash;</span>'
        inl = ""
        for w in ("type", "mode"):
            if compact:
                inl += field_pill(w, a[w], " sm", True) if a[w] else ""
            else:
                mdl += '</td><td class="tm">' + (field_pill(w, a[w], " sm", True) if a[w] else '<span class="dim">&ndash;</span>')
        if inl:
            inl = ' <span class="tm-in">%s</span>' % inl
        h.append(
            '<tr><td><a href="/task/%s">%s</a>%s%s</td><td>%s</td>%s<td class="dt">%s</td><td class="pg">%s</td><td class="st">%s</td></tr>'
            % (esc(slug), esc(a["title"]), tag_html(tags, slug), inl, mdl, sess, esc(fmt_date(slug)), prog, badge)
        )
        if subs and subs.get(slug):
            h.append('<tr class="subrow"><td colspan="%d">%s</td></tr>' % (ncols, subs_html(subs[slug])))
    h.append("</tbody></table></div>")
    return "".join(h)


def other_open(slugs, total_open, subs=None, tags=None):
    if not slugs:
        return ""
    shown = slugs[:DASH_N - 1]
    h = ["<section><h2>Other open (%d)</h2>" % len(slugs), task_table(shown, "open", compact=True, subs=subs, tags=tags)]
    if len(slugs) > len(shown):
        h.append('<p class="more"><a href="/open">View all open (%d) &rarr;</a></p>' % total_open)
    h.append("</section>")
    return "".join(h)


def recent_done(slugs, total_done, subs=None, tags=None):
    h = ["<aside><h2>Recently done</h2>"]
    if not slugs:
        h.append('<p class="empty">Nothing done yet.</p>')
    else:
        h.append('<ul class="rd">')
        for slug in slugs[:5]:
            a = load(slug, "done")
            sess = "<br>" + field_pill("session", a["session"], " sm") if a["session"] else ""
            sb = subs_html(subs[slug]) if subs and subs.get(slug) else ""
            h.append('<li><a href="/task/%s">%s</a>%s<small>%s</small>%s%s</li>' % (esc(slug), esc(a["title"]), tag_html(tags, slug), esc(fmt_date(slug)), sess, sb))
        h.append("</ul>")
        h.append('<p class="more"><a href="/done">View all done (%d) &rarr;</a></p>' % total_done)
    h.append("</aside>")
    return "".join(h)


def index_page():
    open_t = list_dir(TASKS_DIR)
    done_t = list_dir(TASKS_DIR / "done")
    body = nav("dashboard") + "<header><h1>Tasks</h1></header><main>"
    orows, drows, subs, tags = group_tasks(open_t, done_t)
    top = next((s for s in orows if s not in tags), orows[0] if orows else None)
    left = hero(top, drows[0] if drows else None, subs) + other_open([s for s in orows if s != top], len(orows), subs, tags)
    body += '<div class="dash"><div class="mainc">%s</div>%s</div></main>' % (left, recent_done(drows, len(drows), subs, tags))
    return page("Tasks", body, refresh=True)


def parse_page(query, pages):
    try:
        vals = parse_qs(query).get("page", ["1"])
        num = int(vals[0].strip()) if vals and len(vals[0].strip()) < 10 else 1
    except ValueError:
        num = 1
    return min(max(num, 1), pages)


def pager(base, cur, pages, start, end, total):
    def link(num, label, cls=""):
        return '<a class="%s" href="%s?page=%d">%s</a>' % (cls, base, num, label)

    parts = []
    if cur > 1:
        parts.append(link(cur - 1, "&larr; Prev"))
    else:
        parts.append('<span class="dis">&larr; Prev</span>')
    for num in range(1, pages + 1):
        if num == cur:
            parts.append('<span class="cur" aria-current="page">%d</span>' % num)
        else:
            parts.append(link(num, str(num)))
    if cur < pages:
        parts.append(link(cur + 1, "Next &rarr;"))
    else:
        parts.append('<span class="dis">Next &rarr;</span>')
    return '<div class="pager">%s</div><p class="range">Showing %d&ndash;%d of %d</p>' % ("".join(parts), start, end, total)


def list_page(status, query):
    name = "Open" if status == "open" else "Done"
    orows, drows, subs, tags = group_tasks(list_dir(TASKS_DIR), list_dir(TASKS_DIR / "done"))
    items = orows if status == "open" else drows
    total = len(items)
    pages = max(1, -(-total // PER_PAGE))
    cur = parse_page(query, pages)
    chunk = items[(cur - 1) * PER_PAGE:cur * PER_PAGE]
    h = [nav(status), "<header><h1>%s tasks (%d)</h1></header><main>" % (name, total)]
    h.append(task_table(chunk, status, subs=subs, tags=tags) if chunk else '<p class="empty">Nothing here.</p>')
    if total:
        start = (cur - 1) * PER_PAGE + 1
        h.append(pager("/" + status, cur, pages, start, start + len(chunk) - 1, total))
    h.append("</main>")
    return page("%s tasks" % name, "".join(h), refresh=True)


def sidebar(a, slug=None):
    pend = a["pending"]
    h = ['<aside class="side">']
    if a["total"]:
        pct = int(100 * a["done"] / a["total"])
        h.append('<div class="bar"><i style="width:%d%%"></i></div><div class="prog">%d/%d</div>' % (pct, a["done"], a["total"]))
    if not pend:
        h.append('<h2 class="allok">All done &#10003;</h2>')
    else:
        h.append("<h2>Not done (%d)</h2>" % len(pend))
        groups = []
        for it in pend:
            if not groups or groups[-1][0] != it["section"]:
                groups.append((it["section"], []))
            groups[-1][1].append(it)
        for sec, its in groups:
            if sec:
                h.append("<h3>%s</h3>" % inline(sec, slug))
            h.append('<ul class="nd">')
            for it in its:
                tag = ""
                if it["status"]:
                    wait = it["status"].lower().startswith("waiting")
                    tag = ' <span class="tag%s">%s</span>' % (" wait" if wait else "", esc(it["status"]))
                h.append("<li>%s%s</li>" % (inline(it["text"], slug), tag))
            h.append("</ul>")
    h.append("</aside>")
    return "".join(h)


def other_item(slug, folder, name):
    if not md_file(folder, name):
        return esc(name)
    return '<a href="/task/%s/%s">%s</a>' % (esc(slug), quote(name), esc(name))


def task_page(slug):
    found = find_task(slug)
    if not found:
        return None
    status, folder = found
    src = read_text(folder / "PLAN.md")
    a = analyze(src or "", slug)
    badge = '<span class="badge%s">%s</span>' % (" done" if status == "done" else "", "Done" if status == "done" else "Open")
    h = [nav(status), "<header><h1>%s %s</h1>" % (esc(a["title"]), badge)]
    par = find_task(parent_of(slug)) if is_subtask(slug) else None
    if par:
        h.append('<div class="subof">Subtask of <a href="/task/%s">%s</a></div>' % (esc(parent_of(slug)), esc(load(parent_of(slug), par[0])["title"])))
    h.append('<div class="files">%s &middot; %s</div>' % (esc(slug), esc(fmt_date(slug))))
    strip = [field_pill("model", a["model"], " lg") if a["model"] else '<span class="fld none lg"><b>Model</b><span class="v">not set</span></span>']
    if a["session"]:
        strip.append(field_pill("session", a["session"], " lg"))
    elif status == "done":
        strip.append('<span class="fld none lg"><b>Session name</b><span class="v">not set</span></span>')
    for w in ("type", "mode"):
        if a[w]:
            strip.append(field_pill(w, a[w], " lg"))
    h.append('<div class="fields">%s</div></header><main>' % "".join(strip))
    my_subs = group_tasks(list_dir(TASKS_DIR), list_dir(TASKS_DIR / "done"))[2].get(slug)
    if my_subs:
        h.append('<section class="subblk"><h2>Subtasks</h2>%s</section>' % subs_html(my_subs, True))
    if src is None:
        h.append('<p class="empty">No PLAN.md in this folder.</p>')
    else:
        h.append('<div class="tv">%s<div class="plan">%s</div></div>' % (sidebar(a, slug), render_md(src, slug)))
    try:
        others = sorted(p.name for p in folder.iterdir() if p.name != "PLAN.md")
    except OSError:
        others = []
    if others:
        h.append('<div class="files"><strong>Other files</strong><ul>%s</ul></div>' % "".join("<li>%s</li>" % other_item(slug, folder, n) for n in others))
    h.append("</main>")
    return page(a["title"], "".join(h))


def file_page(slug, name):
    found = find_task(slug)
    if not found:
        return None
    status, folder = found
    path = md_file(folder, name)
    src = read_text(path) if path else None
    if src is None:
        return None
    title = analyze(src, name)["title"]
    h = [nav(status), "<header><h1>%s</h1>" % esc(title)]
    h.append('<div class="subof"><a href="/task/%s">&larr; %s</a></div>' % (esc(slug), esc(load(slug, status)["title"])))
    h.append('<div class="files">%s &middot; %s</div></header><main>' % (esc(slug), esc(name)))
    h.append('<div class="plan">%s</div></main>' % render_md(src, slug))
    return page(title, "".join(h))


def about_page():
    body = (
        nav("about")
        + '<header><h1>About</h1></header><main><div class="plan">'
        "<p>Tasks Dashboard is a small, read-only web dashboard for task plans kept as Markdown files.</p>"
        "<p><strong>How it works:</strong> each task is a folder containing a <code>PLAN.md</code>. "
        "Open tasks sit directly in the tasks folder; finished tasks are moved into its <code>done/</code> subfolder. "
        "The dashboard lists open and done tasks, renders each <code>PLAN.md</code>, and highlights what is not done yet.</p>"
        "<p><strong>Data source:</strong> the folder set by <code>TASKS_DIR</code>, mounted read-only into the container. "
        "The dashboard never writes to it.</p>"
        "<p><strong>Adding tasks:</strong> create a folder named <code>YYYY-MM-DD-HHMMSS-task-slug</code> with a "
        "<code>PLAN.md</code> inside. See <code>example/tasks/</code> in the repository for sample plans and the "
        "supported format (Model, Type, Mode and Session name lines, task statuses, open questions).</p>"
        "<p><strong>Subtasks:</strong> a folder named <code>&lt;parent folder&gt;__&lt;step&gt;-&lt;slug&gt;</code> is shown grouped under its parent task.</p>"
        "<p><strong>Tasks path in this container:</strong> <code>%s</code><br>"
        "<strong>Tasks found:</strong> %d open, %d done</p>"
        "</div></main>"
        % (esc(str(TASKS_DIR)), len(list_dir(TASKS_DIR)), len(list_dir(TASKS_DIR / "done")))
    )
    return page("About", body)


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
        parts = urlsplit(self.path)
        path = unquote(parts.path)
        if len(path) > 1 and path.endswith("/") and not path.startswith("/task/"):
            path = path.rstrip("/")
        if path == "/healthz":
            return self.send(200, "ok", "text/plain; charset=utf-8", head)
        if path == "/":
            return self.send(200, index_page(), head=head)
        if path == "/about":
            return self.send(200, about_page(), head=head)
        if path in ("/open", "/done"):
            return self.send(200, list_page(path[1:], parts.query), head=head)
        if path.startswith("/task/"):
            slug, sep, name = path[len("/task/"):].partition("/")
            out = file_page(slug, name) if sep and name != "PLAN.md" else task_page(slug)
            if out is not None:
                return self.send(200, out, head=head)
        self.send(404, page("Not found", nav(None) + '<main><h1>404</h1><p><a href="/">Back</a></p></main>'), head=head)

    def do_GET(self):
        self.handle_req(False)

    def do_HEAD(self):
        self.handle_req(True)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
