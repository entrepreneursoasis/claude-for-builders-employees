"""The dashboard in a real headless browser, on the Itqan practice data.
Average order value matches the analysis rule, no chart label leaves its chart (at normal and very large values, wide
and narrow), the snapshot shows the whole page, and an insight never passes for the filtered view.
Usage: python3 tests/golden/da/test_dashboard.py     (needs Chrome: prints SKIP without one)
"""
import sys, os, re, csv, json, struct, subprocess, tempfile, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(HERE, "..", "..", "..", "plugins", "eo-da", "skills")
SCRIPTS = os.path.join(SK, "3-da-dashboard", "scripts")
XLSX = os.path.join(HERE, "workspace", "input", "data", "itqan-projects-data.xlsx")
T = tempfile.mkdtemp()
fails = 0


def check(name, ok, detail=""):
    global fails
    fails += not ok
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  " + str(detail)[:400]))


def run(script, *args):
    p = subprocess.run([sys.executable, "-B", script] + list(args), capture_output=True, text=True)
    if p.returncode:
        sys.exit("FAILED: %s\n%s%s" % (script, p.stdout, p.stderr))
    return p.stdout


spec = importlib.util.spec_from_file_location("snapshot", os.path.join(SCRIPTS, "snapshot.py"))
snapshot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(snapshot)
CHROME = snapshot.find_browser()
if not CHROME:
    print("SKIP  no Chrome here")
    sys.exit(0)

clean = os.path.join(T, "clean")
run(os.path.join(SK, "1-da-check", "scripts", "clean_data.py"), XLSX, os.path.join(HERE, "cleaning-rules.json"), clean)
dash = os.path.join(T, "dashboard.html")
run(os.path.join(SCRIPTS, "build_dashboard.py"), clean, os.path.join(HERE, "dashboard-config.json"), dash)
HTML = open(dash, encoding="utf-8").read()

PROBE = """<script>
const out = {kpis: [...document.querySelectorAll('.kpi .v')].map(e => e.textContent),
  width: document.documentElement.scrollWidth, height: document.documentElement.scrollHeight, labels: [], insights: []};
document.querySelectorAll('.chart svg').forEach(s => { const W = s.viewBox.baseVal.width;
  s.querySelectorAll('text').forEach(t => { const b = t.getBBox();
    if (b.x < -0.5 || b.x + b.width > W + 0.5) out.labels.push([t.textContent, Math.round(b.x), Math.round(b.x + b.width), W]); }); });
out.overlaps = [];
document.querySelectorAll('.chart svg').forEach(s => { const rows = {};
  s.querySelectorAll('text').forEach(t => { const b = t.getBBox(), y = Math.round(b.y); (rows[y] = rows[y] || []).push([b.x, b.x + b.width, t.textContent]); });
  Object.values(rows).forEach(r => { r.sort((a, c) => a[0] - c[0]); r.forEach((a, i) => { if (i && a[0] < r[i - 1][1] - 0.5) out.overlaps.push([r[i - 1][2], a[2]]); }); }); });
document.querySelectorAll('#sections .insight').forEach(e => out.insights.push({text: e.textContent, muted: !!e.querySelector('.tag') && e.classList.contains('whole')}));
const p = document.createElement('pre'); p.id = 'probe'; p.textContent = JSON.stringify(out); document.body.appendChild(p);
</script>"""


def page(hash_="", scale=1, width=None, act=""):
    """Open a copy of the dashboard and return what the probe saw."""
    html = HTML
    if scale != 1:
        html = html.replace("const C = D.cfg", "D.rows.forEach(r => r[1 + D.dims.length] *= %d); const C = D.cfg" % scale, 1)
    if width:
        html = html.replace("</head>", "<style>.wrap{width:%dpx;margin:0}</style></head>" % width, 1)
    html = html.replace("</body>", "<script>%s</script>%s</body>" % (act, PROBE), 1)
    f = os.path.join(T, "p%d.html" % abs(hash((hash_, scale, width, act))))
    open(f, "w", encoding="utf-8").write(html)
    out = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--user-data-dir=" + tempfile.mkdtemp(), "--window-size=1280,1600",
                          "--virtual-time-budget=3000", "--dump-dom", "file://" + f + hash_], capture_output=True, text=True).stdout
    m = re.search(r'<pre id="probe">(.*?)</pre>', out, re.S)
    if not m:
        sys.exit("FAILED: the probe did not run")
    return json.loads(m.group(1).replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))


def number(text):
    return int(re.sub(r"[^\d]", "", text))


# 1. average order value, same rule as 2-da-analyze: a cancellation is not an order
rows = list(csv.DictReader(open(os.path.join(clean, "Work-Orders.csv"), encoding="utf-8")))
rev = lambda r: float(r["Quantity"]) * float(r["Unit Price (AED)"]) * (1 - float(r["Discount %"]) / 100)


def average(rs):
    real = [r for r in rs if float(r["Quantity"]) > 0]
    return sum(rev(r) for r in real) / len({r["Work Order ID"] for r in real})


full = page()
tender = page("#f0=Tender%20Portal")
check("average order value matches the analysis", number(full["kpis"][2]) == round(average(rows)), "%s vs %d" % (full["kpis"][2], round(average(rows))))
tp = [r for r in rows if r["Channel"] == "Tender Portal"]
check("average order value under a filter", number(tender["kpis"][2]) == round(average(tp)), "%s vs %d" % (tender["kpis"][2], round(average(tp))))
check("revenue KPI still includes cancellations", number(full["kpis"][0]) == round(sum(rev(r) for r in rows)), full["kpis"][0])

# 2. no chart label leaves its chart
check("labels fit, wide", not full["labels"], full["labels"][:4])
check("labels fit, very large values", not page(scale=1000)["labels"], page(scale=1000)["labels"][:4])
narrow = page(scale=1000, width=340)
check("labels fit, very large values on a phone width", not narrow["labels"], narrow["labels"][:4])
check("no two labels overprint, wide", not full["overlaps"], full["overlaps"][:4])
check("no two labels overprint, phone width", not narrow["overlaps"], narrow["overlaps"][:4])

# 3. the snapshot shows the whole page
png = os.path.join(T, "shot.png")
run(os.path.join(SCRIPTS, "snapshot.py"), dash, png)
with open(png, "rb") as f:
    head = f.read(24)
w, h = struct.unpack(">II", head[16:24])
check("snapshot is 1280 wide", w == 1280, w)
check("snapshot holds the whole page", h >= full["height"], "picture %d, page %d" % (h, full["height"]))

# a page with no closing tags is still measured, and no copy of the page stays in the temp folder
tall = os.path.join(T, "tall.html")
open(tall, "w", encoding="utf-8").write('<html><head></head><div style="height:5000px">x</div>')
tmp = tempfile.mkdtemp()
subprocess.run([sys.executable, "-B", os.path.join(SCRIPTS, "snapshot.py"), tall, os.path.join(T, "tall.png")], capture_output=True, env=dict(os.environ, TMPDIR=tmp))
with open(os.path.join(T, "tall.png"), "rb") as f:
    h2 = struct.unpack(">II", f.read(24)[16:24])[1]
check("snapshot measures a page with no closing tags", h2 >= 5000, h2)
check("snapshot leaves nothing in the temp folder", not os.listdir(tmp), os.listdir(tmp))

# a KPI that needs a column it does not have stops the build, instead of showing zero
cfg = json.load(open(os.path.join(HERE, "dashboard-config.json"), encoding="utf-8"))
cfg["fact"].pop("order_id")
bad = os.path.join(T, "bad.json")
json.dump(cfg, open(bad, "w", encoding="utf-8"), ensure_ascii=False)
p = subprocess.run([sys.executable, "-B", os.path.join(SCRIPTS, "build_dashboard.py"), clean, bad, os.path.join(T, "bad.html")], capture_output=True, text=True)
check("KPI without its column stops the build", p.returncode == 2 and "STOP" in p.stdout and "Traceback" not in p.stdout + p.stderr, p.stdout[-200:])

cfg = json.load(open(os.path.join(HERE, "dashboard-config.json"), encoding="utf-8"))
cfg["kpis"] = None
json.dump(cfg, open(bad, "w", encoding="utf-8"), ensure_ascii=False)
p = subprocess.run([sys.executable, "-B", os.path.join(SCRIPTS, "build_dashboard.py"), clean, bad, os.path.join(T, "nokpi.html")], capture_output=True, text=True)
check("a config with no KPIs still builds", p.returncode == 0 and "Traceback" not in p.stdout + p.stderr, (p.stdout + p.stderr)[-200:])

# 4. an insight is written for the whole data: it must not pass for the filtered view
check("no filter: insights show as they are", full["insights"] and not any(i["muted"] for i in full["insights"]), full["insights"][:1])
check("channel filter: every insight is marked", tender["insights"] and all(i["muted"] for i in tender["insights"]), tender["insights"][:1])
dated = page(act="const s=document.getElementById('f-from'); s.value=3; s.dispatchEvent(new Event('change'));")
check("date filter: every insight is marked", dated["insights"] and all(i["muted"] for i in dated["insights"]), dated["insights"][:1])
back = page("#f0=Tender%20Portal", act="document.getElementById('f-reset').click();")
check("reset clears the mark", back["insights"] and not any(i["muted"] for i in back["insights"]), back["insights"][:1])

print("\n%d failures" % fails)
sys.exit(1 if fails else 0)
