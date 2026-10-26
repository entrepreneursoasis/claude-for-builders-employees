"""eo-pa: what can be checked without Gmail. The tracker script builds a valid RTL .xlsx from the golden
rows, reads back with the same values, and fails cleanly on bad input. Triage, brief and weekly content
are checked in Cowork against expected-*.md (tests/checklist-pa.md).
Usage: python3 tests/golden/pa/test_tracker.py
"""
import sys, os, json, subprocess, tempfile, zipfile
import xml.dom.minidom as minidom
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
MAKE = os.path.join(ROOT, "plugins", "eo-pa", "skills", "3-pa-weekly", "scripts", "make_tracker.py")
sys.path.insert(0, os.path.join(ROOT, "plugins", "eo-da", "skills", "1-da-check", "scripts"))
from profile_data import read_xlsx
t = tempfile.mkdtemp()
fails = 0


def check(name, ok, detail=""):
    global fails
    fails += not ok
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  " + detail))


def run(args):
    p = subprocess.run([sys.executable, "-B", MAKE] + args, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


rows = json.load(open(os.path.join(HERE, "weekly-rows.json"), encoding="utf-8"))
out = os.path.join(t, "tracker.xlsx")
rc, msg = run([os.path.join(HERE, "weekly-rows.json"), out])
check("tracker builds", rc == 0, msg)
sheets = read_xlsx(out)
data = sheets.get("المتابعة", [])
check("sheet is named المتابعة", "المتابعة" in sheets)
check("one row per workstream plus header", len(data) == len(rows) + 1, str(len(data)))
check("values read back unchanged", [r[0] for r in data[1:]] == [r["workstream"] for r in rows])
check("every row has a source", all(r.get("source") for r in rows))
z = zipfile.ZipFile(out)
sheet = z.read("xl/worksheets/sheet1.xml").decode()
for part in z.namelist():
    minidom.parseString(z.read(part))
check("all xml parts parse", True)
check("sheet is right-to-left", 'rightToLeft="1"' in sheet)
check("status dropdown present", "<dataValidation" in sheet)
check("Tender Portal row is not marked done", [r for r in rows if "Tender Portal" in r["workstream"]][0]["status"] in ("خطر", "متوقف"))

bad = os.path.join(t, "bad.json"); json.dump([{"workstream": "x", "status": "90%"}, {"workstream": "y", "status": "شغال"}], open(bad, "w", encoding="utf-8"), ensure_ascii=False)
rc, msg = run([bad, os.path.join(t, "b.xlsx")])
check("unknown status kept, one warning line", rc == 0 and "90%" in msg and "Traceback" not in msg, msg)
check("status without shadda matches شغّال", "شغّال 1" in msg, msg)
empty = os.path.join(t, "empty.json"); json.dump([], open(empty, "w"))
rc, msg = run([empty, os.path.join(t, "e.xlsx")]); check("empty rows stop cleanly", rc == 2 and "Traceback" not in msg, msg)
rc, msg = run([os.path.join(t, "nope.json"), os.path.join(t, "n.xlsx")]); check("missing file stops cleanly", rc == 2 and "Traceback" not in msg, msg)
ctl = os.path.join(t, "ctl.json"); json.dump([{"workstream": "a\x0bb", "status": "خلص", "source": "doc\x01"}], open(ctl, "w", encoding="utf-8"))
deep = os.path.join(t, "new", "folder", "x.xlsx")
rc, msg = run([ctl, deep])
ok = rc == 0 and os.path.isfile(deep)
if ok:
    for part in zipfile.ZipFile(deep).namelist():
        minidom.parseString(zipfile.ZipFile(deep).read(part))
check("control characters from .docx stripped, missing folder created", ok, msg)
print("\n%d failures" % fails)
sys.exit(1 if fails else 0)
