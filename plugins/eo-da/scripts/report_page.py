"""Turn a finished .md deliverable into one .html page: cards, a light and a dark theme, the same words.

Usage: python3 report_page.py <deliverables/file.md> [more.md ...] [--primary "#RRGGBB"]
The .md stays the source. This page only shows it: every word comes from the file, nothing is added or
calculated. All text is escaped, so an email quoted in the file cannot run or load anything in the page.
Standard library only. Writes next to the .md, and only inside a deliverables folder.
"""
import sys, os, re, html

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
FONT_CSS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "cairo.css")
SPOT = ("أول شي تعمله الحين", "قرار اليوم", "القرار", "المشكلة", "المشكلة أول", "الخطوة الجاية")
SCORE = ("العلامة", "جدول العلامة", "Check")
PILLS = {"نجح": "ok", "خلص": "ok", "شغّال": "ok", "خطر": "bad", "متوقف": "bad", "بانتظار قرارك": "warn", "يحتاجك اليوم": "bad",
         "رد هالأسبوع": "warn", "ما بدأ": "mute", "ما في تحديث موثق": "mute", "للعلم": "mute"}
LIST = re.compile(r"^\s*(?:[-*]|[0-9٠-٩]+[.)])\s+(.*)$")
ORDERED = re.compile(r"^\s*[0-9٠-٩]+[.)]\s+")
LABEL = re.compile(r"^\*\*(.+?)[:：]\*\*\s*(.*)$")
RULE = re.compile(r"^\|?[\s:|-]+\|?$")

CSS = r"""
/* ksa:start */
:root{color-scheme:light;--bg:#F7F2E7;--surface:#FFFDF8;--surface2:#F1EADA;--line:#E4D9C0;--text:#0E2A20;--text2:#3F5249;--muted:#5F6E65;--primary:#00693E;--hero:#00472B;--hero2:#00693E;--hero-ink:#FBF6EA;--gold:#B8893A;--gold-ink:#7A5A16;--gold-soft:#F6ECD2;--gold-bright:#E2C27A;--alert:#B3401E;--alert-bg:#FBE9E1;--ok:#00693E;--ok-bg:#DFF0E6;--shadow:0 1px 2px rgba(14,42,32,.05),0 14px 34px -16px rgba(14,42,32,.2);--star:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='72' height='72' viewBox='0 0 72 72'%3E%3Cg fill='none' stroke='%23E2C27A' stroke-opacity='.16'%3E%3Crect x='20' y='20' width='32' height='32'/%3E%3Crect x='20' y='20' width='32' height='32' transform='rotate(45 36 36)'/%3E%3C/g%3E%3C/svg%3E");--head:"Cairo","IBM Plex Sans Arabic","Geeza Pro","Segoe UI",Tahoma,sans-serif;--font:"IBM Plex Sans Arabic","Cairo","Geeza Pro","Segoe UI",Tahoma,"Noto Sans Arabic",sans-serif}
:root[data-theme="dark"]{color-scheme:dark;--bg:#06170F;--surface:#0C2419;--surface2:#123022;--line:#1F4332;--text:#F3EEDF;--text2:#C3CDC2;--muted:#94A79B;--primary:#3EC28A;--hero:#03110B;--hero2:#0B3222;--hero-ink:#F7F1E1;--gold:#D9B568;--gold-ink:#E7CC8E;--gold-soft:#2B2612;--gold-bright:#E7CC8E;--alert:#F0906E;--alert-bg:#3A1E14;--ok:#5FD3A2;--ok-bg:#103526;--shadow:0 1px 2px rgba(0,0,0,.4),0 16px 36px -18px rgba(0,0,0,.7)}
/* ksa:end */
*{box-sizing:border-box}
html,body{margin:0;background:var(--bg);color:var(--text);font-family:var(--font);line-height:1.75}
.hero{background:var(--star),linear-gradient(135deg,var(--hero),var(--hero2));color:var(--hero-ink);border-bottom:3px solid var(--gold-bright);padding-block:30px 34px;padding-inline:max(18px,env(safe-area-inset-left,0px))}
.in{max-width:1040px;margin:0 auto}
.top{display:flex;justify-content:space-between;align-items:center;gap:12px}
.eye{font-family:var(--head);font-weight:700;font-size:.82rem;color:var(--gold-bright)}
h1{font-family:var(--head);font-weight:800;font-size:clamp(1.55rem,4vw,2.3rem);line-height:1.3;margin:10px 0 4px;text-wrap:balance}
.meta{color:var(--hero-ink);opacity:.82;font-size:.9rem;margin:0}
.mode{font:inherit;font-family:var(--head);font-weight:700;font-size:.8rem;color:var(--hero-ink);background:rgba(255,255,255,.1);border:1px solid rgba(226,194,122,.55);border-radius:99px;padding:5px 14px;cursor:pointer;white-space:nowrap}
.wrap{max-width:1040px;margin:0 auto;padding:22px max(18px,env(safe-area-inset-left,0px)) 40px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.card{min-width:0;background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:20px 22px;box-shadow:var(--shadow);position:relative}
.card::before{content:"";position:absolute;inset-inline-start:22px;top:-1px;width:44px;height:3px;border-radius:0 0 3px 3px;background:var(--gold)}
.full{grid-column:1/-1}
.spot{background:linear-gradient(135deg,var(--hero),var(--hero2));color:var(--hero-ink);border-color:var(--gold);grid-column:1/-1}
.spot .lab{font-family:var(--head);font-weight:700;font-size:.82rem;color:var(--gold-bright);display:block;margin-bottom:2px}
.spot p{font-size:1.1rem;font-weight:600;margin:0}
.spot h2{color:var(--gold-bright)}
.spot code{background:rgba(255,255,255,.12);color:inherit}
.fact{grid-column:1/-1;padding-block:14px}
.fact .lab{font-family:var(--head);font-weight:700;color:var(--gold-ink);margin-inline-end:6px}
.fact p{margin:0}
.gap{border-color:var(--gold);background:var(--gold-soft)}
h2{font-family:var(--head);font-weight:800;font-size:1.12rem;color:var(--primary);margin:0 0 8px;line-height:1.5}
h3{font-family:var(--head);font-weight:700;font-size:.98rem;color:var(--gold-ink);margin:16px 0 6px}
p{margin:0 0 10px}
ul,ol{margin:0 0 10px;padding-inline-start:22px}
li{margin-bottom:5px}
li::marker{color:var(--gold);font-weight:700}
blockquote{margin:0 0 10px;padding:6px 14px;border-inline-start:3px solid var(--gold);background:var(--surface2);border-radius:8px}
hr{border:0;border-top:1px solid var(--line);margin:14px 0}
code{font-size:.86em;background:var(--surface2);border-radius:6px;padding:1px 6px;direction:ltr;unicode-bidi:isolate;overflow-wrap:anywhere}
.tw{overflow-x:auto;margin:6px 0 10px;border:1px solid var(--line);border-radius:12px}
table{width:100%;border-collapse:collapse;font-size:.88rem}
th{font-family:var(--head);font-weight:700;background:var(--surface2);color:var(--text);text-align:start;padding:9px 12px;white-space:nowrap}
td{padding:9px 12px;border-top:1px solid var(--line);vertical-align:top}
tr:hover td{background:var(--surface2)}
.pill{display:inline-block;font-family:var(--head);font-weight:700;font-size:.76rem;border-radius:99px;padding:1px 10px;white-space:nowrap}
.pill.ok{background:var(--ok-bg);color:var(--ok)}.pill.bad{background:var(--alert-bg);color:var(--alert)}.pill.warn{background:var(--gold-soft);color:var(--gold-ink)}.pill.mute{background:var(--surface2);color:var(--muted)}
details.card summary{font-family:var(--head);font-weight:800;color:var(--primary);cursor:pointer}
details.card[open] summary{margin-bottom:10px}
footer{grid-column:1/-1;color:var(--muted);font-size:.76rem;text-align:center;padding-top:6px}
@media (max-width:720px){.wrap{grid-template-columns:minmax(0,1fr)}.card{padding:16px}}
@media print{.mode{display:none}.card{box-shadow:none;break-inside:avoid}body,html{background:#fff}}
"""
JS = """
(function(){var r=document.documentElement,b=document.getElementById('mode');
function set(t){r.dataset.theme=t;b.textContent=t==='dark'?'☀ فاتح':'☾ داكن';b.setAttribute('aria-pressed',t==='dark');}
var t='light';try{t=localStorage.getItem('ksa-theme')||'light'}catch(e){}
set(t);b.onclick=function(){var n=r.dataset.theme==='dark'?'light':'dark';set(n);try{localStorage.setItem('ksa-theme',n)}catch(e){}};
addEventListener('beforeprint',function(){document.querySelectorAll('details').forEach(function(d){d.open=true})});})();
"""


def inline(text):
    out = []
    for i, part in enumerate(re.split(r"`([^`]*)`", text)):
        if i % 2:
            out.append("<code>%s</code>" % html.escape(part, quote=True))
        else:
            e = html.escape(part, quote=True)
            out.append(re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", e))
    return "".join(out)


def cells(line):
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def cell(text, score):
    t = text.strip()
    if t in PILLS:
        return '<span class="pill %s">%s</span>' % (PILLS[t], html.escape(t))
    if score and re.fullmatch(r"[0-9٠-٩]+", t):
        n = int(t.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")))
        return '<span class="pill %s">%s</span>' % ("ok" if n >= 9 else "warn", html.escape(t))
    return inline(text)


def body(lines, score=False):
    """Markdown lines to escaped HTML: tables, lists, quotes, small headings, paragraphs."""
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1
        elif ln.lstrip().startswith("|") and i + 1 < len(lines) and RULE.match(lines[i + 1].strip()) and "-" in lines[i + 1]:
            head = cells(ln)
            i += 2
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(cells(lines[i]))
                i += 1
            th = "".join("<th>%s</th>" % inline(h) for h in head)
            tr = "".join("<tr>%s</tr>" % "".join('<td dir="auto">%s</td>' % cell(c, score) for c in r) for r in rows)
            out.append('<div class="tw"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (th, tr))
        elif LIST.match(ln):
            tag = "ol" if ORDERED.match(ln) else "ul"
            items = []
            while i < len(lines) and LIST.match(lines[i]):
                items.append('<li dir="auto">%s</li>' % inline(LIST.match(lines[i]).group(1)))
                i += 1
            out.append("<%s>%s</%s>" % (tag, "".join(items), tag))
        elif ln.startswith("#"):
            out.append("<h3>%s</h3>" % inline(ln.lstrip("#").strip()))
            i += 1
        elif ln.startswith(">"):
            q = []
            while i < len(lines) and lines[i].startswith(">"):
                q.append(inline(lines[i].lstrip("> ").rstrip()))
                i += 1
            out.append('<blockquote dir="auto">%s</blockquote>' % "<br>".join(q))
        elif re.fullmatch(r"\s*-{3,}\s*", ln):
            out.append("<hr>")
            i += 1
        else:
            p = []
            while i < len(lines) and lines[i].strip() and not (LIST.match(lines[i]) or lines[i].startswith(("#", ">", "|"))):
                p.append(inline(lines[i].rstrip()))
                i += 1
            if p:
                out.append('<p dir="auto">%s</p>' % "<br>".join(p))
            else:
                out.append('<p dir="auto">%s</p>' % inline(lines[i]))
                i += 1
    return "".join(out)


def page(text, name, primary=None):
    lines = text.replace("\r\n", "\n").split("\n")
    title, intro, sections, cur = "", [], [], None
    for ln in lines:
        if ln.startswith("# ") and not title:
            title = ln[2:].strip()
        elif ln.startswith("## "):
            cur = [ln[3:].strip(), []]
            sections.append(cur)
        elif cur is None:
            intro.append(ln)
        else:
            cur[1].append(ln)
    parts = re.split(r"\s+·\s+", title or name)
    head = next((x for x in parts if re.search(r"[\u0600-\u06ff]", x)), parts[0])
    eye = " · ".join(x for x in parts if x != head)
    meta, cards, rest = [], [], []
    for ln in intro:
        m = LABEL.match(ln.strip())
        if m:
            kind = "spot" if m.group(1).strip() in SPOT else "fact"
            lab = '<span class="lab">%s</span>' % inline(m.group(1).strip())
            cards.append('<section class="card %s">%s<p dir="auto">%s</p></section>' % (kind, lab, inline(m.group(2))) if kind == "fact"
                         else '<section class="card spot">%s<p dir="auto">%s</p></section>' % (lab, inline(m.group(2))))
        elif ln.strip() and not meta and not cards:
            meta.append(ln.strip())
        else:
            rest.append(ln)
    if any(x.strip() for x in rest):
        cards.append('<section class="card full">%s</section>' % body(rest))
    tail = []
    for name2, ls in sections:
        low = name2.strip()
        key = low.split("(")[0].strip()
        has_table = any(x.lstrip().startswith("|") for x in ls)
        size = sum(len(x) for x in ls)
        if key in SCORE:
            tail.append('<details class="card full"><summary>%s</summary>%s</details>' % (inline(low), body(ls, score=True)))
            continue
        kind = "spot" if key in SPOT else ("gap" if key.startswith("GAP") or key.startswith("الناقص") else "")
        wide = has_table or size > 520 or kind == "spot"
        cards.append('<section class="card %s %s"><h2>%s</h2>%s</section>' % (kind, "full" if wide else "", inline(low), body(ls)))
    style = CSS
    if primary:
        style += ":root{--hero:%s;--hero2:%s}:root:not([data-theme=dark]){--primary:%s}" % (primary, primary, primary)
    font = ""
    if os.path.isfile(FONT_CSS):
        font = "<style>%s</style>" % open(FONT_CSS, encoding="utf-8").read()
    csp = "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; font-src data:; img-src data:"
    return ('<!doctype html><html lang="ar" dir="rtl" data-theme="light"><head><meta charset="utf-8">'
            '<meta http-equiv="Content-Security-Policy" content="%s">'
            '<meta name="viewport" content="width=device-width,initial-scale=1"><title>%s</title>%s<style>%s</style></head><body>'
            '<header class="hero"><div class="in"><div class="top"><span class="eye">%s</span>'
            '<button class="mode" id="mode" type="button"></button></div><h1>%s</h1>%s</div></header>'
            '<main class="wrap">%s%s<footer>نفس نص %s</footer></main><script>%s</script></body></html>'
            % (csp, html.escape(head), font, style, inline(eye), inline(head),
               '<p class="meta" dir="auto">%s</p>' % inline(meta[0]) if meta else "",
               "".join(cards), "".join(tail), html.escape(name), JS))


def main():
    args, primary = sys.argv[1:], None
    if "--primary" in args:
        i = args.index("--primary")
        value = args[i + 1] if i + 1 < len(args) else ""
        primary = value if re.fullmatch(r"#[0-9a-fA-F]{6}", value) else None
        del args[i:i + 2]
    if not args:
        print(__doc__)
        sys.exit(1)
    bad = 0
    for path in args:
        full = os.path.abspath(path)
        if not full.lower().endswith(".md") or not os.path.isfile(full):
            print("STOP: ما لقيت ملف .md: %s" % path)
            bad += 1
            continue
        if "deliverables" not in full.replace("\\", "/").split("/"):
            print("STOP: الصفحة بتنكتب جوّا deliverables بس: %s" % path)
            bad += 1
            continue
        out = full[:-3] + ".html"
        name = os.path.basename(full)
        tmp = out + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(page(open(full, encoding="utf-8").read(), name, primary))
        os.replace(tmp, out)
        print("OK   %s" % os.path.basename(out))
    sys.exit(2 if bad else 0)


if __name__ == "__main__":
    main()
