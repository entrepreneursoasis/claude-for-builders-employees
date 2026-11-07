"""runs.py: run folders, step folders, find, retire, archive and the pre-3.6 tidy. Usage: python3 tests/test_runs.py"""
import sys, os, subprocess, tempfile, shutil, filecmp, inspect, importlib.util, datetime, time, stat

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "..", "plugins")
RUNS = os.path.join(P, "eo-da", "scripts", "runs.py")
fails = 0


def check(name, ok, detail=""):
    global fails
    fails += not ok
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, ("  " + detail) if detail and not ok else ""))


def run(cwd, *args):
    r = subprocess.run([sys.executable, RUNS] + list(args), cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


def ws(index=""):
    d = tempfile.mkdtemp(prefix="runs-")
    os.makedirs(os.path.join(d, "deliverables"))
    if index:
        open(os.path.join(d, "INDEX.md"), "w", encoding="utf-8").write(index)
    return d


def touch(d, rel, text="x"):
    p = os.path.join(d, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(text)
    return p


def ls(d, rel="deliverables"):
    return sorted(os.listdir(os.path.join(d, rel)))


# the three copies are the same file
for code in ("eo-pa", "eo-sms"):
    check("runs.py identical in %s" % code, filecmp.cmp(RUNS, os.path.join(P, code, "scripts", "runs.py"), shallow=False))

# datalib carries the same newest() and version()
def mod(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
r = mod(RUNS)
dl = mod(os.path.join(P, "eo-da", "skills", "2-da-analyze", "scripts", "datalib.py"))
for fn in ("newest", "version"):
    check("datalib.%s is the same code as runs.%s" % (fn, fn), inspect.getsource(getattr(r, fn)) == inspect.getsource(getattr(dl, fn)))
check("datalib VERSION pattern matches runs", r.VERSION.pattern == dl.VERSION.pattern)

# new: name, clock, اليوم=, collision
d = ws("مجلد الجولة: - · الوقت: UTC+4\n")
c, o = run(d, "new", "auto", "--now", "2026-11-07-1430")
check("new makes date-time-label", c == 0 and "RUN: deliverables/2026-11-07-1430-auto" in o and os.path.isdir(os.path.join(d, "deliverables", "2026-11-07-1430-auto")), o)
c, o = run(d, "new", "auto", "--now", "2026-11-07-1430")
check("same minute gets -2", "RUN: deliverables/2026-11-07-1430-auto-2" in o, o)
utc = datetime.datetime.now(datetime.timezone.utc)
c, o = run(d, "new", "customize")
want = (utc + datetime.timedelta(hours=4)).strftime("%H")
check("UTC+4 from INDEX sets the hour", "RUN: deliverables/" in o and o.split("RUN: deliverables/")[1][11:13] in (want, (utc + datetime.timedelta(hours=4, minutes=1)).strftime("%H")), o)
d2 = ws("اليوم=2026-01-15 · الوقت: UTC+3\n")
c, o = run(d2, "new", "agentic")
check("اليوم= wins for the date", "RUN: deliverables/2026-01-15-" in o, o)
c, o = run(d2, "new", "Auto Run!")
check("label is cleaned to latin lower case", "-auto-run" in o, o)
c, o = run(d2, "new", "!!!")
check("an empty label stops in one line", c == 2 and o.startswith("STOP:") and "Traceback" not in o, o)
c, o = run(d2, "new", "auto", "--now", "nope")
check("a bad --now stops", c == 2 and "STOP:" in o and "Traceback" not in o, o)

# step
c, o = run(d, "step", "deliverables/2026-11-07-1430-auto", "1-da-check")
check("step makes the skill folder and working/", c == 0 and os.path.isdir(os.path.join(d, "deliverables/2026-11-07-1430-auto/1-da-check/working")), o)
c, o = run(d, "step", "deliverables/archive", "1-da-check")
check("step refuses a folder that is not a run", c == 2 and "STOP:" in o, o)
c, o = run(d, "step", "deliverables/2026-11-07-1430-auto", "../x")
check("step refuses a bad skill name", c == 2 and "STOP:" in o, o)

# current
d3 = ws()
run(d3, "new", "auto", "--now", "2026-11-07-1000")
open(os.path.join(d3, "INDEX.md"), "w", encoding="utf-8").write("مجلد الجولة: deliverables/2026-11-07-1000-auto · الوقت: UTC+3\nالخطوة الجاية: /da-start auto\n")
c, o = run(d3, "current")
check("current names the open round", o.strip() == "RUN: deliverables/2026-11-07-1000-auto", o)
open(os.path.join(d3, "INDEX.md"), "w", encoding="utf-8").write("مجلد الجولة: deliverables/2026-11-07-1000-auto\nالخطوة الجاية: خلصت الجولة\n")
c, o = run(d3, "current")
check("a finished round is not open", o.strip() == "NONE", o)
open(os.path.join(d3, "INDEX.md"), "w", encoding="utf-8").write("مجلد الجولة: deliverables/2026-11-07-1000-auto\n| 2026-11-07 | خلصت الجولة السابقة | x |\nالخطوة الجاية: /da-start auto\n")
c, o = run(d3, "current")
check("a change-log row saying خلصت الجولة does not close the round", o.strip().startswith("RUN:"), o)

# find: newest run first, -2 before the base, archive last, folders
d4 = ws()
touch(d4, "deliverables/2026-11-06-0900-auto/2-da-analyze/working/itqan-answers.json")
touch(d4, "deliverables/2026-11-07-0900-auto/2-da-analyze/working/itqan-answers.json")
touch(d4, "deliverables/2026-11-07-0900-auto/2-da-analyze/working/itqan-answers-2.json")
touch(d4, "deliverables/archive/2026-11-08-0900-auto/2-da-analyze/working/itqan-answers.json")
c, o = run(d4, "find", "*-answers*.json")
check("find: newest current run, highest -N", "FOUND: deliverables/2026-11-07-0900-auto/2-da-analyze/working/itqan-answers-2.json" in o and "DATE: 2026-11-07" in o, o)
shutil.rmtree(os.path.join(d4, "deliverables", "2026-11-07-0900-auto"))
shutil.rmtree(os.path.join(d4, "deliverables", "2026-11-06-0900-auto"))
c, o = run(d4, "find", "*-answers*.json")
check("find falls back to the archive", "FOUND: deliverables/archive/2026-11-08-0900-auto/" in o, o)
touch(d4, "deliverables/archive/legacy-2026-11-07/itqan-ceo-brief-2026-11-05.md")
c, o = run(d4, "find", "*-ceo-brief*.md")
check("find in legacy dates from the file name", "DATE: 2026-11-05" in o, o)
os.makedirs(os.path.join(d4, "deliverables", "2026-11-09-0900-auto", "1-da-check", "working", "itqan-clean-data"))
check("datalib finds the same clean-data folder as runs", r.newest(os.path.join(d4, "deliverables"), "*-clean-data*", dirs=True) == dl.newest(os.path.join(d4, "deliverables"), "*-clean-data*", dirs=True) is not None)
cwd = os.getcwd()
os.chdir(os.path.join(d4, "deliverables", "2026-11-09-0900-auto", "2-da-analyze") if os.path.isdir(os.path.join(d4, "deliverables", "2026-11-09-0900-auto", "2-da-analyze")) else os.path.join(d4, "deliverables", "2026-11-09-0900-auto"))
os.environ.pop("DA_CLEAN_DIR", None)
try:
    got = dl.clean_dir()
    check("datalib.clean_dir walks up from a step folder", got.endswith(os.path.join("1-da-check", "working", "itqan-clean-data")), got)
finally:
    os.chdir(cwd)
d12 = ws()
touch(d12, "deliverables/working/itqan-answers-2026-11-07.json")
c, o = run(d12, "find", "*-answers*.json")
check("find reaches loose pre-3.6 files before the tidy", "FOUND: deliverables/working/itqan-answers-2026-11-07.json" in o, o)
c, o = run(d4, "find", "*-nothing*")
check("find with no match prints NONE", o.strip() == "NONE", o)
c, o = run(ws(), "find", "*")
check("find in an empty deliverables prints NONE", o.strip() == "NONE", o)

# retire
d5 = ws()
f = touch(d5, "deliverables/2026-11-07-0900-auto/2-da-analyze/itqan-analysis.md", "v1")
c, o = run(d5, "retire", "deliverables/2026-11-07-0900-auto/2-da-analyze/itqan-analysis.md")
check("retire moves to archive at the same path", c == 0 and not os.path.exists(f) and os.path.isfile(os.path.join(d5, "deliverables/archive/2026-11-07-0900-auto/2-da-analyze/itqan-analysis.md")), o)
touch(d5, "deliverables/2026-11-07-0900-auto/2-da-analyze/itqan-analysis.md", "v2")
run(d5, "retire", "deliverables/2026-11-07-0900-auto/2-da-analyze/itqan-analysis.md")
check("a second retire never overwrites", os.path.isfile(os.path.join(d5, "deliverables/archive/2026-11-07-0900-auto/2-da-analyze/itqan-analysis-2.md")))
c, o = run(d5, "retire", "INDEX.md")
check("retire refuses a file outside a run", c == 2 and "STOP:" in o, o)
c, o = run(d5, "retire", "deliverables/archive/2026-11-07-0900-auto/2-da-analyze/itqan-analysis.md")
check("retire refuses a file already in the archive", c == 2, o)

# archive rule: five rounds/customizes, the open round, single steps for seven days
d6 = ws()
for i in range(1, 8):
    os.makedirs(os.path.join(d6, "deliverables", "2026-11-0%d-0900-auto" % i))
os.makedirs(os.path.join(d6, "deliverables", "2026-10-01-0900-agentic"))  # the open round, oldest of all
os.makedirs(os.path.join(d6, "deliverables", "2026-11-01-0730-2-pa-ceo-brief"))
os.makedirs(os.path.join(d6, "deliverables", "2026-11-12-0730-2-pa-ceo-brief"))
open(os.path.join(d6, "INDEX.md"), "w", encoding="utf-8").write("مجلد الجولة: deliverables/2026-10-01-0900-agentic\nالخطوة الجاية: /da-start agentic\n")
c, o = run(d6, "new", "customize", "--now", "2026-11-13-1000")
have = ls(d6)
check("keeps the five newest rounds/customizes", all(x in have for x in ["2026-11-13-1000-customize", "2026-11-07-0900-auto", "2026-11-06-0900-auto", "2026-11-05-0900-auto", "2026-11-04-0900-auto"]), str(have))
check("older rounds go to the archive", "2026-11-03-0900-auto" not in have and os.path.isdir(os.path.join(d6, "deliverables/archive/2026-11-01-0900-auto")), str(have))
check("the open round stays even when old", "2026-10-01-0900-agentic" in have, str(have))
check("single steps stay seven days", "2026-11-12-0730-2-pa-ceo-brief" in have and "2026-11-01-0730-2-pa-ceo-brief" not in have, str(have))
check("new reports how many it archived", "ARCHIVED:" in o, o)

# scheduled: moves nothing
d7 = ws()
for i in range(1, 8):
    os.makedirs(os.path.join(d7, "deliverables", "2026-11-0%d-0900-auto" % i))
touch(d7, "deliverables/old-file.md")
c, o = run(d7, "new", "2-pa-ceo-brief", "--scheduled", "--now", "2026-11-20-0730")
check("a scheduled run moves nothing", len(ls(d7)) == 9 and "old-file.md" in ls(d7) and "ARCHIVED" not in o and "TIDY" not in o, str(ls(d7)))

# legacy tidy
d8 = ws("## الجولة الحالية\n| # | الخطوة | الحالة | العلامة | الملف | ملف الشغل | التاريخ |\n|---|---|---|---|---|---|---|\n"
        "| 1 | فحص البيانات | نجح | 9 | deliverables/itqan-data-check-2026-11-07.md | - | 2026-11-07 |\n\nالخطوة الجاية: خلصت الجولة\n")
touch(d8, "deliverables/README.md")
touch(d8, "deliverables/itqan-data-check-2026-11-07.md")
touch(d8, "deliverables/itqan-DA-2.plugin")
touch(d8, "deliverables/.DS_Store")
touch(d8, "deliverables/working/itqan-answers-2026-11-07.json")
touch(d8, "deliverables/working/itqan-clean-data-2026-11-07/Clients.csv")
touch(d8, "deliverables/drafts/README.md")
c, o = run(d8, "new", "auto", "--now", "2026-11-07-1500")
have = ls(d8)
check("tidy leaves only run folders, archive, README and hidden files", have == [".DS_Store", "2026-11-07-1500-auto", "README.md", "archive"], str(have))
leg = os.path.join(d8, "deliverables", "archive", "legacy-2026-11-07")
check("tidy keeps everything in legacy-<date>", all(os.path.exists(os.path.join(leg, x)) for x in ["itqan-data-check-2026-11-07.md", "itqan-DA-2.plugin", "working/itqan-clean-data-2026-11-07/Clients.csv", "drafts/README.md"]))
check("tidy says how many files", "TIDY: 5" in o, o)
c, o = run(d8, "find", "*-answers*")
check("find reaches legacy files", "FOUND: deliverables/archive/legacy-2026-11-07/working/itqan-answers-2026-11-07.json" in o, o)

d9 = ws("## الجولة الحالية\n| # | الخطوة | الحالة | العلامة | الملف | ملف الشغل | التاريخ |\n|---|---|---|---|---|---|---|\n"
        "| 1 | فحص البيانات | نجح | 9 | deliverables/itqan-data-check-2026-11-07.md | - | 2026-11-07 |\n"
        "| 2 | التحليل | ما بدأ | - | - | - | - |\n\n## وين الشغل\n| المخرجات | deliverables/ | جهازك |\nالخطوة الجاية: /da-start agentic\n")
touch(d9, "deliverables/itqan-data-check-2026-11-07.md")
c, o = run(d9, "new", "auto", "--now", "2026-11-07-1500")
check("an open old round waits, nothing moves", "WAIT:" in o and "itqan-data-check-2026-11-07.md" in ls(d9), o)
d10 = ws("## وين الشغل\n| المخرجات | deliverables/ | جهازك |\n## الجولة الحالية\n| 1 | فحص البيانات | ما بدأ | - | - | - | - |\n\nالخطوة الجاية: /da-start setup\n")
touch(d10, "deliverables/x.md")
c, o = run(d10, "new", "auto", "--now", "2026-11-07-1500")
check("a fresh INDEX with no step done tidies", "TIDY: 1" in o, o)

# a refused move carries on
if os.name == "posix" and os.geteuid() != 0:
    d11 = ws()
    for i in range(1, 8):
        os.makedirs(os.path.join(d11, "deliverables", "2026-11-0%d-0900-auto" % i))
    os.makedirs(os.path.join(d11, "deliverables", "archive"))
    os.chmod(os.path.join(d11, "deliverables", "archive"), stat.S_IRUSR | stat.S_IXUSR)
    try:
        c, o = run(d11, "new", "auto", "--now", "2026-11-09-1000")
        check("a refused move is reported, the run folder still made", c == 0 and "KEPT:" in o and "2026-11-09-1000-auto" in ls(d11) and "Traceback" not in o, o)
    finally:
        os.chmod(os.path.join(d11, "deliverables", "archive"), stat.S_IRWXU)

d13 = ws()
for i in range(1, 8):
    os.makedirs(os.path.join(d13, "deliverables", "2026-11-0%d-0900-auto" % i))
touch(d13, "deliverables/2026-11-01-0900-auto/2-da-analyze/itqan-analysis-2.md", "v2")
touch(d13, "deliverables/2026-11-01-0900-auto/2-da-analyze/itqan-analysis.md", "v1")
run(d13, "retire", "deliverables/2026-11-01-0900-auto/2-da-analyze/itqan-analysis.md")
c, o = run(d13, "new", "auto", "--now", "2026-11-09-1000")
arch = os.path.join(d13, "deliverables", "archive")
check("an archived run merges with its retired files, no -2 split", "2026-11-01-0900-auto-2" not in os.listdir(arch)
      and os.path.isfile(os.path.join(arch, "2026-11-01-0900-auto/2-da-analyze/itqan-analysis.md"))
      and os.path.isfile(os.path.join(arch, "2026-11-01-0900-auto/2-da-analyze/itqan-analysis-2.md"))
      and "2026-11-01-0900-auto" not in ls(d13), str(os.listdir(arch)))
c, o = run(ws(), "nope")
check("an unknown command stops in one line", c == 2 and o.startswith("STOP:"), o)
sys.exit(1 if fails else 0)
