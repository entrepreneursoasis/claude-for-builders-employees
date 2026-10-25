"""Runs the eo-da scripts on noor-beauty-data.xlsx and checks them against the plan's acceptance bar
AND against the trainer key (compute_key.py), run live.

Usage: python3 tests/golden/da/run_golden.py <noor-beauty-data.xlsx> [<compute_key.py>]
compute_key.py: second argument, else $DA_KEY, else the course-assets copy next to the xlsx
(<assets>/06-data/x.xlsx -> <assets>/03-day2/s1-excel-to-dashboard-example/compute_key.py).
If the key is not found the run stops before writing anything: RESULTS.md only ever holds a full run.
Writes tests/golden/da/RESULTS.md and noor-dashboard.html. Exit code 1 if any check fails.
"""
import sys, os, json, subprocess, tempfile, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SK = os.path.join(ROOT, "plugins", "eo-da", "skills")
if len(sys.argv) < 2 or not os.path.isfile(sys.argv[1]):
    print(__doc__)
    sys.exit(2)
xlsx = os.path.abspath(sys.argv[1])
assets = os.path.abspath(os.path.join(os.path.dirname(xlsx), ".."))
key_py = sys.argv[2] if len(sys.argv) > 2 else os.environ.get("DA_KEY") or os.path.join(assets, "03-day2", "s1-excel-to-dashboard-example", "compute_key.py")
if not os.path.isfile(key_py):
    sys.exit("STOP: trainer key not found at %s. Pass it as the second argument or set DA_KEY. Nothing written." % key_py)
assets = os.path.abspath(os.path.join(os.path.dirname(key_py), "..", ".."))
tmp = tempfile.mkdtemp()


def run(args, env=None):
    p = subprocess.run([sys.executable, "-B"] + args, capture_output=True, text=True, env=env)
    if p.returncode:
        print(p.stdout, p.stderr)
        sys.exit("FAILED: " + " ".join(args))
    return p.stdout


# 1. plugin scripts
prof = os.path.join(tmp, "profile.json")
run([os.path.join(SK, "1-da-check", "scripts", "profile_data.py"), xlsx, "--json", prof])
clean = os.path.join(tmp, "noor-clean-data-golden")
run([os.path.join(SK, "1-da-check", "scripts", "clean_data.py"), xlsx, os.path.join(HERE, "cleaning-rules.json"), clean])
env = dict(os.environ, DA_CLEAN_DIR=clean)
ans = json.loads(run([os.path.join(HERE, "analysis.py")], env))
json.dump(ans, open(os.path.join(HERE, "answers.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
dash = os.path.join(HERE, "noor-dashboard.html")
dash_out = run([os.path.join(SK, "3-da-dashboard", "scripts", "build_dashboard.py"), clean, os.path.join(HERE, "dashboard-config.json"), dash])
dash_total = int(re.search(r"total=(\d+)", dash_out).group(1))
html = open(dash, encoding="utf-8").read()
P = {s["sheet"]: s for s in json.load(open(prof, encoding="utf-8"))}
col = {c["column"]: c for c in P["Sales"]["profile"]}
log = open(os.path.join(clean, "cleaning-log.md"), encoding="utf-8").read()

# 2. trainer key, live (its own import path points one folder too high, so we set PYTHONPATH)
key_env = dict(os.environ, PYTHONPATH=os.path.join(assets, "03-day2", "skills", "ar", "excel-to-dashboard", "scripts"))
K = json.loads(run([key_py, xlsx], key_env))
inv = {i[0]: i for i in K["inventory"]} if K else {}

# 2b. the dashboard in a real headless browser: KPIs unfiltered and with a channel filter from the link
import csv, glob, shutil
sales = list(csv.DictReader(open(os.path.join(clean, "Sales.csv"), encoding="utf-8")))
rev = lambda r: float(r["Quantity"]) * float(r["Unit Price (AED)"]) * (1 - float(r["Discount %"]) / 100)
tiktok_rev = round(sum(rev(r) for r in sales if r["Channel"] == "TikTok Shop"))
orders = len({r["Order ID"] for r in sales if float(r["Quantity"]) > 0})
chrome = next((c for c in ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", shutil.which("google-chrome") or "", shutil.which("chromium") or ""] if c and os.path.isfile(c)), None)
def kpis(hash_=""):
    if not chrome:
        return None
    out = subprocess.run([chrome, "--headless=new", "--disable-gpu", "--user-data-dir=" + tempfile.mkdtemp(), "--virtual-time-budget=3000",
                          "--dump-dom", "file://" + dash + hash_], capture_output=True, text=True).stdout
    return [int(re.sub(r"[^\d]", "", v)) for v in re.findall(r'class="v">([^<]*)', out)[:2]]
k_all, k_tt = kpis(), kpis("#f0=TikTok%20Shop")

# 3. checks: (name, plan bar, trainer key, plugin actual)
cover = {c[0]: c for c in ans["q5_lowest_cover"]}
checks = [
    ("Exact duplicate rows (Sales)", 35, None, P["Sales"]["exact_duplicate_rows"]),
    ("Blank cities (Sales)", 60, None, col["City"]["blanks"]),
    ("Negative quantities (Sales)", 8, None, col["Quantity"]["negatives"]),
    ("Zero prices (Sales)", 6, None, col["Unit Price (AED)"]["zeros"]),
    ("Channel rows with variant spelling", 45, None, col["Channel"].get("rows_with_variant_spelling")),
    ("Rows after cleaning", 7919, K and K["rows_after_dedup"], ans["rows_after_clean"]),
    ("Net revenue (AED)", 856830, K and K["net_revenue"], ans["net_revenue"]),
    ("TikTok Shop share, first 3 months (%)", 9.2, K and K["channel_share_first3"]["TikTok Shop"], ans["q1_channel_share_first3"]["TikTok Shop"]),
    ("TikTok Shop share, last 3 months (%)", 29.7, K and K["channel_share_last3"]["TikTok Shop"], ans["q1_channel_share_last3"]["TikTok Shop"]),
    ("ROAS by channel", None, K and K["roas_by_channel"], ans["q2_roas_by_channel"]),
    ("ROAS under 1 on every channel", True, K and all(v < 1 for v in K["roas_by_channel"].values()), all(v < 1 for v in ans["q2_roas_by_channel"].values())),
    ("Orders per customer, Instagram-acquired", None, K and K["orders_per_customer_by_acquisition"]["Instagram"], ans["q3_orders_per_customer_by_acquisition"]["Instagram"]),
    ("Top SKU by revenue", None, K and K["top_skus"][0][0], ans["q4_top_skus"][0][0]),
    ("Products under reorder level", None, K and sum(1 for i in K["inventory"] if i[5]), ans["q5_under_reorder_count"]),
    ("SK-001 months of cover", 0.5, K and inv["SK-001"][4], cover["SK-001"][4]),
    ("Most overstocked SKU", None, K and K["inventory"][-1][0], ans["q5_highest_cover"][0]),
    ("Dashboard total = net revenue (AED)", 856830, K and K["net_revenue"], dash_total),
    ("Cleaning log: duplicates removed", 35, None, int(re.search(r"exact duplicate rows removed \| (\d+)", log).group(1))),
    ("Cleaning log: city blanks filled", 60, None, int(re.search(r"City: .*?blanks filled from Customers \| (\d+)", log).group(1))),
    ("Cleaning log: zero prices fixed", 6, None, int(re.search(r"zero values replaced from Products \| (\d+)", log).group(1))),
    ("Cleaning log: negatives kept", 8, None, int(re.search(r"Quantity: .*?negative values kept.*?\| (\d+)", log).group(1))),
    ("Dashboard in browser: revenue KPI unfiltered", 856830, K and K["net_revenue"], k_all and k_all[0]),
    ("Dashboard in browser: orders KPI excludes returns", None, orders, k_all and k_all[1]),
    ("Dashboard in browser: TikTok Shop filter from the link", None, tiktok_rev, k_tt and k_tt[0]),
    ("Dashboard has no CDN script", True, None, "<script src=" not in html),
    ("Dashboard is RTL Arabic", True, None, '<html lang="ar" dir="rtl">' in html),
    ("Dashboard embeds no Customer ID", True, None, "C1000" not in html and "Customer ID" not in html.split("const D =")[1].split("const C =")[0]),
]
lines = ["# eo-da golden test · Noor Beauty", "",
         "Input: `AINE-Assets/06-data/noor-beauty-data.xlsx`. Plan bar: `13-employees-v2/00-PLAN.md` section 3. "
         "Trainer key: `03-day2/s1-excel-to-dashboard-example/compute_key.py`, run live.", "",
         "| Check | Plan bar | Trainer key | Plugin actual | Result |", "|---|---|---|---|---|"]
fails = 0
for name, bar, key, act in checks:
    ok = (bar is None or bar == act) and (key is None or key == act) and not (bar is None and key is None)
    fails += not ok
    show = lambda v: "" if v is None else (json.dumps(v, ensure_ascii=False) if isinstance(v, dict) else str(v))
    lines.append("| %s | %s | %s | %s | %s |" % (name, show(bar), show(key), show(act), "PASS" if ok else "FAIL"))
lines += ["", "**%d of %d checks pass.**" % (len(checks) - fails, len(checks))]
open(os.path.join(HERE, "RESULTS.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("\n".join(lines))
sys.exit(1 if fails else 0)
