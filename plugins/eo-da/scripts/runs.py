"""deliverables/: one folder per run, one folder per step, and an archive. Every skill and the start command use this.

Usage (run from the workspace root, the folder that holds INDEX.md and deliverables/):
  python3 runs.py new <label> [--scheduled] [--now YYYY-MM-DD-HHMM]
        a run folder deliverables/YYYY-MM-DD-HHMM-<label>. Label: auto, agentic, customize, or a skill name.
        Then, unless --scheduled: older folders go to deliverables/archive/ (the five newest rounds and customizes stay,
        the open round stays, single-step folders stay seven days), and loose files from before 3.6 go to
        deliverables/archive/legacy-<date>/ (only when no old round is open).
  python3 runs.py step <run folder> <skill>      makes <run>/<skill>/working/
  python3 runs.py current                        the open round's folder from INDEX.md, or NONE
  python3 runs.py find "<pattern>"               newest file or folder whose name matches, current runs before the archive
  python3 runs.py retire <file>                  moves a replaced file into deliverables/archive/ at the same path

Time: the founder's clock, from «الوقت: UTC+3» in INDEX.md (the Cowork machine may run on UTC); «اليوم=YYYY-MM-DD»
in INDEX.md wins for the date. Nothing is ever deleted. A move the folder refuses is reported and skipped.
Exit: 0 fine, 2 STOP (one line in Arabic and English). Standard library only.
"""
import sys, os, re, shutil, fnmatch, datetime

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DELIV, ARCHIVE, INDEX = "deliverables", "archive", "INDEX.md"
KEEP_ROUNDS, KEEP_DAYS = 5, 7
ROUND_LABELS = ("auto", "agentic")
RUN = re.compile(r"^(\d{4}-\d{2}-\d{2})-(\d{4})(?:-([a-z0-9][a-z0-9-]*))?$")
VERSION = re.compile(r"-(\d+)(?=\.[^.]+$|$)")
OPEN_RUN = re.compile(r"مجلد الجولة:\s*`?([^\s`·|]+)")
CLOCK = re.compile(r"الوقت:\s*UTC\s*([+-])\s*(\d{1,2})(?::(\d{2}))?")
TODAY = re.compile(r"اليوم=(\d{4}-\d{2}-\d{2})")
FINISHED = re.compile(r"^الخطوة الجاية:\s*خلصت الجولة", re.M)
STEP_ROW = re.compile(r"^\|\s*\d+\s*\|[^|]*\|\s*([^|]*?)\s*\|[^|]*\|\s*`?(deliverables/[^|`\s]+)", re.M)


def stop(ar, en):
    print("STOP: %s\n      %s" % (ar, en))
    sys.exit(2)


def index_text():
    try:
        return open(INDEX, encoding="utf-8-sig").read()
    except (OSError, UnicodeDecodeError):
        return ""


def now(text, forced=None):
    """The founder's date and time as (YYYY-MM-DD, HHMM)."""
    if forced:
        m = re.match(r"^(\d{4}-\d{2}-\d{2})-(\d{4})$", forced)
        if not m:
            stop("--now لازم يكون YYYY-MM-DD-HHMM", "--now must be YYYY-MM-DD-HHMM")
        return m.group(1), m.group(2)
    c = CLOCK.search(text)
    if c:
        mins = int(c.group(2)) * 60 + int(c.group(3) or 0)
        t = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) + datetime.timedelta(minutes=mins if c.group(1) == "+" else -mins)
    else:
        t = datetime.datetime.now()
    d = TODAY.search(text)
    return (d.group(1) if d else t.strftime("%Y-%m-%d")), t.strftime("%H%M")


# newest() and version() are copied as they are into eo-da's datalib.py; tests/test_runs.py keeps them identical.
def version(name):
    m = VERSION.search(name)
    return int(m.group(1)) if m else 1


def newest(deliv, pattern, dirs=None):
    """Newest file or folder under deliv whose name matches pattern: current runs first (newest run, then highest
    -N, then latest change), then the archive (latest change), then loose files from before 3.6.
    dirs=True folders only, False files only."""
    def hits(top):
        out = []
        for d, ds, fs in os.walk(top):
            ds[:] = sorted(x for x in ds if not x.startswith(".") and not (d == deliv and x == "archive"))
            names = (ds if dirs is not False else []) + (fs if dirs is not True else [])
            for n in names:
                if fnmatch.fnmatch(n, pattern) and not n.startswith("."):
                    out.append(os.path.join(d, n))
        return out

    def changed(p):
        try:
            return os.path.getmtime(p)
        except OSError:
            return 0

    if not os.path.isdir(deliv):
        return None
    runs = sorted((r for r in os.listdir(deliv) if re.match(r"^\d{4}-\d{2}-\d{2}-\d{4}", r)), reverse=True)
    for r in runs:
        found = hits(os.path.join(deliv, r))
        if found:
            return max(found, key=lambda p: (version(os.path.basename(p)), changed(p)))
    found = hits(os.path.join(deliv, "archive"))
    if not found:  # a workspace from before 3.6, not tidied yet
        found = [p for p in hits(deliv) if not re.match(r"^\d{4}-\d{2}-\d{2}-\d{4}", os.path.relpath(p, deliv))]
    return max(found, key=changed) if found else None


def open_round(text):
    """The open round's run folder, or None. Open: INDEX names a folder that exists and the round is not finished."""
    m = OPEN_RUN.search(text)
    if not m or m.group(1) in ("-", "ما في") or FINISHED.search(text):
        return None
    path = m.group(1).rstrip("/")
    return path if os.path.isdir(path) else None


def legacy_open(text):
    """A round started by a version before 3.6 that is not finished: a row of the round table points at a file."""
    if OPEN_RUN.search(text) or FINISHED.search(text):
        return False
    table = text.split("## الجولة الحالية", 1)[1].split("\n## ", 1)[0] if "## الجولة الحالية" in text else ""
    return any(status != "ما بدأ" for status, _ in STEP_ROW.findall(table))


def move(src, dest_dir, label):
    """Move src into dest_dir, never over anything. Returns the new path or None."""
    dest = os.path.join(dest_dir, os.path.basename(src))
    n = 2
    while os.path.exists(dest):
        root, ext = os.path.splitext(os.path.join(dest_dir, os.path.basename(src)))
        dest, n = "%s-%d%s" % (root, n, ext), n + 1
    try:
        os.makedirs(dest_dir, exist_ok=True)
        shutil.move(src, dest)
        return dest
    except OSError as e:
        print("KEPT: %s · ما قدرت أنقله للأرشيف (%s). الشغل كمّل. · Could not move it; carrying on." % (src, e.__class__.__name__))
        return None


def merge(src, dest_dir):
    """Move the run folder src into dest_dir. If the archive already holds a folder of that name (files retired
    from this run earlier), merge into it so one run stays in one archive folder. Returns True when all moved."""
    dest = os.path.join(dest_dir, os.path.basename(src))
    if not os.path.isdir(dest):
        return move(src, dest_dir, src) is not None
    ok = True
    for n in sorted(os.listdir(src)):
        s, d = os.path.join(src, n), os.path.join(dest, n)
        if os.path.isdir(s) and os.path.isdir(d):
            ok = merge(s, dest) and ok
        else:
            ok = (move(s, dest, s) is not None) and ok
    if ok:
        try:
            os.rmdir(src)  # empty now: everything inside was moved
        except OSError:
            pass
    return ok


def kind(name):
    m = RUN.match(name)
    label = (m.group(3) or "") if m else ""
    base = re.sub(r"-\d+$", "", label)
    if base in ROUND_LABELS or base == "customize":
        return "keep5"
    return "single"


def archive_old(text, made, date):
    """Move older run folders into the archive by the rule in the header."""
    keep = {os.path.normpath(made)}
    o = open_round(text)
    if o:
        keep.add(os.path.normpath(o))
    runs = sorted((r for r in os.listdir(DELIV) if RUN.match(r)), reverse=True)
    rounds = [r for r in runs if kind(r) == "keep5"]
    for r in rounds[:KEEP_ROUNDS]:
        keep.add(os.path.normpath(os.path.join(DELIV, r)))
    today = datetime.date.fromisoformat(date)
    moved = 0
    for r in runs:
        p = os.path.normpath(os.path.join(DELIV, r))
        if p in keep:
            continue
        if kind(r) == "single":
            age = (today - datetime.date.fromisoformat(RUN.match(r).group(1))).days
            if age < KEEP_DAYS:
                continue
        if merge(p, os.path.join(DELIV, ARCHIVE)):
            moved += 1
    if moved:
        print("ARCHIVED: %d · %d مجلد قديم انتقل لـ %s/%s/" % (moved, moved, DELIV, ARCHIVE))


def tidy_legacy(text, date):
    """Loose files and the old drafts/ and working/ folders from before 3.6 move to archive/legacy-<date>/."""
    loose = [n for n in sorted(os.listdir(DELIV))
             if not n.startswith(".") and n != ARCHIVE and n.lower() != "readme.md" and not RUN.match(n)]
    if not loose:
        return
    if legacy_open(text):
        print("WAIT: في جولة مفتوحة من النسخة القديمة: خلّصها أو ابدأ من جديد، وبعدها بنرتّب الملفات القديمة."
              " · An old round is still open; old files stay until it ends.")
        return
    dest = os.path.join(DELIV, ARCHIVE, "legacy-%s" % date)
    count = 0
    for n in loose:
        src = os.path.join(DELIV, n)
        size = sum(len(fs) for _, _, fs in os.walk(src)) if os.path.isdir(src) else 1
        if move(src, dest, n):
            count += size
    if count:
        print("TIDY: %d · رتّبت %d ملف قديم بـ %s/" % (count, count, dest))


def cmd_new(args):
    scheduled = "--scheduled" in args
    forced = None
    if "--now" in args:
        i = args.index("--now")
        forced = args[i + 1] if i + 1 < len(args) else ""
        args = args[:i] + args[i + 2:]
    args = [a for a in args if a != "--scheduled"]
    if len(args) != 1:
        stop("اكتب اسم الجولة: auto أو agentic أو customize أو اسم المهارة.", "Give one label.")
    label = re.sub(r"[^a-z0-9-]+", "-", args[0].lower()).strip("-")
    if not label:
        stop("اسم الجولة لازم يكون حروف لاتينية صغيرة أو أرقام.", "The label must be lower-case Latin letters or digits.")
    text = index_text()
    date, hhmm = now(text, forced)
    os.makedirs(DELIV, exist_ok=True)
    name = "%s-%s-%s" % (date, hhmm, label)
    path, n = os.path.join(DELIV, name), 2
    while os.path.exists(path):
        path, n = os.path.join(DELIV, "%s-%d" % (name, n)), n + 1
    try:
        os.makedirs(path)
    except OSError as e:
        stop("ما قدرت أعمل مجلد الجولة: %s" % e.__class__.__name__, "Could not create the run folder.")
    print("RUN: %s" % path.replace(os.sep, "/"))
    if not scheduled:
        archive_old(text, path, date)
        tidy_legacy(text, date)


def cmd_step(args):
    if len(args) != 2:
        stop("اكتب مجلد الجولة واسم المهارة.", "Give the run folder and the skill name.")
    run, skill = args[0].rstrip("/"), args[1]
    if not re.match(r"^\d+-[a-z]+-[a-z0-9-]+$", skill):
        stop("اسم المهارة مش مفهوم: %s" % skill, "Unknown skill name.")
    parts = os.path.normpath(run).split(os.sep)
    if len(parts) != 2 or parts[0] != DELIV or not RUN.match(parts[1]) or not os.path.isdir(run):
        stop("مجلد الجولة لازم يكون deliverables/<التاريخ-الوقت-الاسم> وموجود: %s" % run, "Not a run folder: %s" % run)
    path = os.path.join(run, skill)
    os.makedirs(os.path.join(path, "working"), exist_ok=True)
    print("STEP: %s" % path.replace(os.sep, "/"))


def cmd_current(_):
    o = open_round(index_text())
    print("RUN: %s" % o.replace(os.sep, "/") if o else "NONE")


def cmd_find(args):
    if len(args) != 1:
        stop("اكتب نمط الاسم، مثل \"*-answers*.json\".", "Give one name pattern.")
    p = newest(DELIV, args[0])
    if not p:
        print("NONE")
        return
    print("FOUND: %s" % p.replace(os.sep, "/"))
    m = re.search(r"(\d{4}-\d{2}-\d{2})-\d{4}", p) or re.search(r"(\d{4}-\d{2}-\d{2})", os.path.basename(p))
    print("DATE: %s" % (m.group(1) if m else datetime.date.fromtimestamp(os.path.getmtime(p)).isoformat()))


def cmd_retire(args):
    if len(args) != 1:
        stop("اكتب الملف اللي انستبدل.", "Give the replaced file.")
    src = os.path.normpath(args[0])
    parts = src.split(os.sep)
    if len(parts) < 3 or parts[0] != DELIV or parts[1] == ARCHIVE or not os.path.exists(src):
        stop("الأرشفة لملف جوّا مجلد جولة بـ deliverables بس: %s" % args[0], "Only a file inside a run folder can be retired.")
    dest = move(src, os.path.join(DELIV, ARCHIVE, *parts[1:-1]), src)
    if dest:
        print("ARCHIVED: %s" % dest.replace(os.sep, "/"))


def main():
    cmds = {"new": cmd_new, "step": cmd_step, "current": cmd_current, "find": cmd_find, "retire": cmd_retire}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        stop("الأوامر: new، step، current، find، retire.", "Commands: new, step, current, find, retire.")
    cmds[sys.argv[1]](sys.argv[2:])


if __name__ == "__main__":
    main()
