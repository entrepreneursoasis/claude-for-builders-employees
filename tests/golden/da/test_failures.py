"""Failure paths a student will hit: each must give one clear STOP line (exit 2), never a traceback.
Usage: python3 tests/golden/da/test_failures.py
"""
import sys, os, subprocess, tempfile, json, zipfile
HERE = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(HERE, "..", "..", "..", "plugins", "eo-da", "skills")
PROFILE = os.path.join(SK, "1-da-check", "scripts", "profile_data.py")
CLEAN = os.path.join(SK, "1-da-check", "scripts", "clean_data.py")
DASH = os.path.join(SK, "3-da-dashboard", "scripts", "build_dashboard.py")
t = tempfile.mkdtemp()


def f(name, content, mode="w"):
    p = os.path.join(t, name)
    with open(p, mode, **({} if "b" in mode else {"encoding": "utf-8"})) as h:
        h.write(content)
    return p


def run(args, env=None):
    p = subprocess.run([sys.executable, "-B"] + args, capture_output=True, text=True, env=env, cwd=t)
    return p.returncode, p.stdout + p.stderr


ok_csv = f("orders.csv", "﻿الطلب,المدينة,المبلغ\nA1,دبي,100\nA2,,250\nA1,دبي,100\n")
rules = f("rules.json", json.dumps({"dedupe": ["orders"], "blank_to": {"orders": {"المدينة": "غير معروف"}}}))
bad_sheet = f("bad-sheet.json", json.dumps({"dedupe": ["Sales"]}))
bad_col = f("bad-col.json", json.dumps({"normalize": {"orders": ["Channel"]}}))
z = os.path.join(t, "broken.xlsx"); open(z, "wb").write(b"not a zip at all")
enc = os.path.join(t, "locked.xlsx"); open(enc, "wb").write(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\0" * 64)
xls = f("old.xls", b"\xd0\xcf\x11\xe0", "wb")
empty = f("empty.csv", "")
latin1 = f("latin.csv", "name,city\nJos\xe9,Doha\n".encode("latin-1"), "wb")
clean_ok = os.path.join(t, "x-clean-data-2026-10-25")
cfg_private = f("cfg-private.json", json.dumps({"fact": {"sheet": "orders", "date": "الطلب", "value": {"column": "المبلغ"}}, "filters": [{"column": "Customer Name"}]}))

cases = [
    ("missing file", [PROFILE, os.path.join(t, "nope.xlsx")], 2, "ما لقيت الملف"),
    ("old .xls", [PROFILE, xls], 2, ".xls"),
    ("corrupt xlsx", [PROFILE, z], 2, "مقفول بكلمة سر أو خربان"),
    ("password-protected xlsx", [PROFILE, enc], 2, "مقفول بكلمة سر أو خربان"),
    ("empty csv", [PROFILE, empty], 2, "فاضي"),
    ("non UTF-8 csv", [PROFILE, latin1], 2, "UTF-8"),
    ("Arabic headers + BOM csv profiles", [PROFILE, ok_csv], 0, "المدينة"),
    ("Arabic csv cleans, Arabic file name kept", [CLEAN, ok_csv, rules, clean_ok], 0, "exact duplicate rows removed"),
    ("rule names unknown sheet", [CLEAN, ok_csv, bad_sheet, os.path.join(t, "o2")], 2, "ما في ورقة"),
    ("rule names unknown column", [CLEAN, ok_csv, bad_col, os.path.join(t, "o3")], 2, "ما في عمود"),
    ("dashboard refuses personal-data filter", [DASH, clean_ok, cfg_private, os.path.join(t, "d.html")], 2, "بيانات شخصية"),
]
fails = 0
for name, args, code, needle in cases:
    rc, out = run(args)
    ok = rc == code and needle in out and "Traceback" not in out
    fails += not ok
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  (exit %s)\n%s" % (rc, out)))

# datalib: no clean data folder gives a STOP line, not a traceback
rc, out = run(["-c", "import sys; sys.path.insert(0, %r); from datalib import load; load('Sales')" % os.path.join(SK, "2-da-analyze", "scripts")],
              env={k: v for k, v in os.environ.items() if k != "DA_CLEAN_DIR"})
ok = rc != 0 and "/1-da-check" in out and "Traceback" not in out
fails += not ok
print("%s  datalib without clean data%s" % ("PASS" if ok else "FAIL", "" if ok else "\n" + out))
print("\n%d failures" % fails)
sys.exit(1 if fails else 0)
