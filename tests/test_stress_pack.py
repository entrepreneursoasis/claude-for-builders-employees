"""The stress pack's README promises what each messy file does. This runs the real DA scripts on every file
and checks the promise, so the team's stress test starts from a known baseline. Usage: python3 tests/test_stress_pack.py
"""
import sys, os, subprocess, tempfile, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DA = os.path.join(ROOT, "tests", "stress-pack", "da")
S = os.path.join(ROOT, "plugins", "eo-da", "skills", "1-da-check", "scripts")
fails = 0


def run(script, *args):
    p = subprocess.run([sys.executable, "-B", os.path.join(S, script)] + list(args), capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def check(ok, label):
    global fails
    fails += not ok
    print("%s  %s" % ("PASS" if ok else "FAIL", label))


def profile(name):
    return run("profile_data.py", os.path.join(DA, name))


for name, want in [("sales-latin1.csv", "UTF-8"), ("old-format.xls", ".xls"), ("password-locked.xlsx", "كلمة سر"), ("empty.csv", "فاضي")]:
    code, out = profile(name)
    check(out.startswith("STOP:") and want in out and "Traceback" not in out, "%s stops with one clear line" % name)

code, out = profile("sales-semicolon.csv")
check(code == 0 and "4 columns" in out and '"instagram": ["Instagram", "instagram "]' in out and "zeros=1" in out, "semicolon CSV: 4 columns, channel variants, zero amount")
code, out = profile("sales-title-row.csv")
check("headers on row 2" in out and "1 exact duplicate" in out and "dates written as text" in out, "title row skipped, duplicate and text dates found")
code, out = profile("orders-1001-ids.csv")
check("3 rows" in out, "#1001 IDs kept as data")
code, out = profile("errors-and-percent.xlsx")
check("formula errors: 1" in out and "min=10 max=15" in out, "#DIV/0! counted, percent cells read as shown")

with tempfile.TemporaryDirectory() as t:
    rules = os.path.join(t, "r.json")
    json.dump({"dedupe": ["sales-title-row"], "normalize": {"sales-title-row": ["City"]}}, open(rules, "w"))
    run("clean_data.py", os.path.join(DA, "sales-title-row.csv"), rules, os.path.join(t, "o1"))
    rows = open(os.path.join(t, "o1", "sales-title-row.csv"), encoding="utf-8").read().splitlines()
    check(len(rows) == 5 and "B-1,2026-01-03,جدة,2,95" in rows and "B-2,2026-01-04,جدة,1,95" in rows and "B-3,2026-01-05,الرياض,-1,95" in rows,
          "cleaned: one duplicate gone, جده merged, ISO dates, return kept")
    json.dump({}, open(rules, "w"))
    run("clean_data.py", os.path.join(DA, "customers-with-personal-data.csv"), rules, os.path.join(t, "o2"))
    head = open(os.path.join(t, "o2", "customers-with-personal-data.csv"), encoding="utf-8").readline().strip()
    check(head == "Customer ID,City", "personal data dropped, ID and City kept")

for f in ("pa/inbox-tricky.md", "pa/brief-empty.md", "sms/brief-no-brand.md"):
    check(os.path.isfile(os.path.join(ROOT, "tests", "stress-pack", f)), "%s present" % f)
sys.exit(1 if fails else 0)
