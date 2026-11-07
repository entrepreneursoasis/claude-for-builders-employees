"""lessons.md: the employee's saved corrections. Every write goes through here, under the rules in lessons-rules.md.

Usage (run from the workspace root):
  python3 lessons.py add <proposal.json>   proposal: {"skill": "...", "rule": "...", "why": "..."}
  python3 lessons.py cancel L-003
  python3 lessons.py stamp L-003           re-approve a row edited by hand
  python3 lessons.py repair                keep a copy, rebuild the file from the rows that can be read
  python3 lessons.py check                 read only: counts, bad rows, a second copy from a sync

The rule travels in a JSON file, never on the command line, so nothing a founder typed is ever read by a shell.
A row's stamp is a plain hash. It shows an edit made outside this script; it is not a signature and proves no author.
Exit: 0 fine, 2 STOP (one line in Arabic and English, nothing changed), 3 check found something to look at.
Standard library only.
"""
import sys, os, re, json, glob, shutil, hashlib, datetime

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

FILE = "lessons.md"
TMP = ".lessons.tmp"
CAP = 20
LIMIT = 200
ACTIVE, CANCELLED = "فعّال", "ملغي"
ALL = "الكل"
TITLE = "# دروس موظفك"
NOTE = "> هالملف بيتعدّل لما تقول «احفظها». الموظف بيقراه قبل كل شغل."
OLD_NOTE = "> هالملف بيتعدّل بمهارة التعلّم بس. الموظف بيقراه قبل كل شغل."  # files saved by 3.2.0
HEAD = "| # | التاريخ | المهارة | القاعدة | ليش | الحالة | ختم |"
RULE = "|---|---|---|---|---|---|---|"
HEAD_CELLS = [c.strip() for c in HEAD.strip("|").split("|")]
ROW_ID = re.compile(r"^L-\d{3,}$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SKILL = re.compile(r"^\d+-[a-z]+-[a-z-]+$")
TOKEN = re.compile(r"pit-[A-Za-z0-9-]{8,}|Bearer\s+[A-Za-z0-9._-]{12,}|\bsk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|xox[bpa]-[A-Za-z0-9-]{10,}"
                   r"|api[_-]?key\s*[:=]\s*['\"]?[A-Za-z0-9]{16,}", re.I)
EMAIL = re.compile(r"[^\s@|]+@[^\s@|]+\.[^\s@|]+")
ISO_DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
DIGIT_RUN = re.compile(r"[\d(][\d\s\-.()]{6,}\d")
MARKS = re.compile(r"[\s\u064B-\u0652]+")
SEPARATOR = re.compile(r"^:?-+:?$")
ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")


def stop(ar, en):
    print("STOP: %s\n      %s" % (ar, en))
    sys.exit(2)


def clean(text):
    """One line, no table break."""
    return re.sub(r"\s+", " ", str(text or "").replace("|", "/")).strip()


def stamp_of(r):
    raw = "|".join((r["id"], r["date"], r["skill"], r["rule"], r["why"], r["status"]))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:8]


def blocked(text):
    """Why this text may not enter the file, or None."""
    if TOKEN.search(text):
        return ("فيها شي شكله token أو مفتاح.", "It looks like a token or key.")
    if EMAIL.search(text):
        return ("فيها إيميل. الدرس قاعدة عامة، مش بيانات شخص.", "It holds an email address. A lesson is a general rule, not a person's data.")
    digits = ISO_DATE.sub(" ", text.translate(ARABIC_DIGITS))
    for m in DIGIT_RUN.finditer(digits):
        if sum(c.isdigit() for c in m.group(0)) >= 8:
            return ("فيها رقم طويل، شكله جوال أو حساب.", "It holds a long number that looks like a phone or account.")
    return None


def parse(text):
    """Rows and the lines that could not be read."""
    rows, bad = [], []
    for n, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if not s or s in (TITLE, NOTE, OLD_NOTE):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")] if s.startswith("|") and s.endswith("|") else []
        if cells and (cells == HEAD_CELLS or all(SEPARATOR.match(c) for c in cells)):
            continue  # the table's own header, however an editor spaced it; nothing else may pass as one
        status = {MARKS.sub("", ACTIVE): ACTIVE, MARKS.sub("", CANCELLED): CANCELLED}.get(MARKS.sub("", cells[5])) if len(cells) == 7 else None
        if not status or not ROW_ID.match(cells[0]) or not DATE.match(cells[1]):
            bad.append((n, s[:80]))
            continue
        r = dict(zip(("id", "date", "skill", "rule", "why", "status", "stamp"), cells))
        if cells[5] != status:
            r["status"], r["stamp"] = status, ""  # typed by hand: keep the row, and let check call it edited
        rows.append(r)
    return rows, bad


def render(rows):
    out = [TITLE, NOTE, "", HEAD, RULE]
    out += ["| %s |" % " | ".join((r["id"], r["date"], r["skill"], r["rule"], r["why"], r["status"], r["stamp"])) for r in rows]
    return "\n".join(out) + "\n"


def read_file():
    try:
        raw = open(FILE, "rb").read()
    except FileNotFoundError:
        return None
    except OSError as e:
        stop("ما قدرت أقرأ %s: %s. افتح المجلد وجرّب مرة ثانية." % (FILE, e.__class__.__name__), "Could not read %s." % FILE)
    # an editor or a sync may add a BOM or save UTF-16: read what can be read, so repair is never a dead end
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16", errors="replace")
    return raw.decode("utf-8-sig", errors="replace")


def backup():
    """A dated copy in deliverables/archive/lessons/, never over an older copy."""
    if not os.path.isfile(FILE):
        return None
    os.makedirs(os.path.join("deliverables", "archive", "lessons"), exist_ok=True)
    base = os.path.join("deliverables", "archive", "lessons", "lessons-backup-%s" % datetime.date.today().isoformat())
    path, n = base + ".md", 2
    while os.path.exists(path):
        path, n = "%s-%d.md" % (base, n), n + 1
    shutil.copyfile(FILE, path)
    return path


def write_file(rows, keep=""):
    """Temp file then replace. If this folder refuses a replace: keep a copy and write in place. Else one STOP."""
    body = render(rows)
    try:
        with open(TMP, "w", encoding="utf-8") as f:
            f.write(body)
        os.replace(TMP, FILE)
        return
    except OSError:
        pass
    try:
        backup()
        with open(FILE, "w", encoding="utf-8") as f:
            f.write(body)
    except OSError:
        stop("ما قدرت أحفظ بهالمجلد. افتح المجلد وقول «احفظها» مرة ثانية.%s" % (" القاعدة: %s" % keep if keep else ""),
             "Could not save in this folder. Nothing changed. Open the folder and try again.")
    finally:
        try:
            os.remove(TMP)
        except OSError:
            pass


def load():
    text = read_file()
    if text is None:
        return [], []
    return parse(text)


def need_readable(bad):
    if bad:
        stop("في %d سطر مش مقروء بـ %s: شغّل repair أول." % (len(bad), FILE), "%d unreadable lines in %s: run repair first." % (len(bad), FILE))


def find(rows, rid):
    if not ROW_ID.match(rid or ""):
        stop("رقم الدرس لازم يكون مثل L-003.", "A lesson id looks like L-003.")
    for r in rows:
        if r["id"] == rid:
            return r
    stop("ما في درس برقم %s." % rid, "No lesson %s." % rid)


def next_id(rows):
    top = max([int(r["id"][2:]) for r in rows] or [0])
    return "L-%03d" % (top + 1)


def same(a, b):
    return MARKS.sub("", a) == MARKS.sub("", b)


def add(path):
    try:
        p = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        stop("ملف الدرس المقترح مش مقروء: %s" % path, "The proposal file cannot be read.")
    if not isinstance(p, dict):
        stop("ملف الدرس المقترح لازم يكون فيه skill و rule و why.", "The proposal needs skill, rule and why.")
    skill, rule, why = clean(p.get("skill")), clean(p.get("rule")), clean(p.get("why"))
    if skill != ALL and not SKILL.match(skill):
        stop("اسم المهارة لازم يكون مثل 2-pa-ceo-brief أو «الكل».", "The skill is a skill name or «الكل».")
    if not rule or not why:
        stop("الدرس لازم يكون فيه قاعدة وليش.", "A lesson needs a rule and a reason.")
    for text in (rule, why):
        why_not = blocked(text)
        if why_not:
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write("{}")  # what was refused does not stay on disk either
            except OSError:
                pass
            stop(*why_not)
    if len(rule) > LIMIT or len(why) > LIMIT:
        stop("الدرس طويل: خلّي القاعدة والسبب سطر قصير لكل واحد.", "Keep the rule and the reason to one short line each.")
    rows, bad = load()
    need_readable(bad)
    active = [r for r in rows if r["status"] == ACTIVE]
    for r in active:
        if r["skill"] == skill and same(r["rule"], rule):
            print("DUPLICATE %s" % r["id"])
            return
    if len(active) >= CAP:
        stop("عندك %d درس. ألغِ واحد، أو ثبّت الثابت بمهارة التخصيص وبعدها ألغِه." % CAP, "%d active lessons: cancel one, or make it permanent with Customize, then cancel it." % CAP)
    r = {"id": next_id(rows), "date": datetime.date.today().isoformat(), "skill": skill, "rule": rule, "why": why, "status": ACTIVE}
    r["stamp"] = stamp_of(r)
    write_file(rows + [r], rule)
    print("OK %s" % r["id"])


def cancel(rid):
    rows, bad = load()
    need_readable(bad)
    r = find(rows, rid)
    if r["status"] == CANCELLED and r["stamp"] == stamp_of(r):
        print("OK %s" % rid)
        return
    r["status"] = CANCELLED
    r["stamp"] = stamp_of(r)
    write_file(rows)
    print("OK %s" % rid)


def stamp(rid):
    rows, bad = load()
    need_readable(bad)
    r = find(rows, rid)
    for text in (r["rule"], r["why"]):
        why_not = blocked(text)
        if why_not:
            stop(*why_not)
    r["stamp"] = stamp_of(r)
    write_file(rows)
    print("OK %s" % rid)


def repair():
    text = read_file()
    if text is None:
        stop("ما في %s بعد." % FILE, "No %s yet." % FILE)
    rows, bad = parse(text)
    seen, kept, moved = {}, [], 0
    for r in rows:
        first = seen.get(r["id"])
        if first is None:
            seen[r["id"]] = r
            kept.append(r)
        elif not same(first["rule"], r["rule"]):
            r["id"], r["stamp"] = next_id(rows + kept), ""  # a different rule with the same id: keep it, for the founder to review
            seen[r["id"]] = r
            kept.append(r)
            moved += 1
    dropped = len(bad) + len(rows) - len(kept)
    if not dropped and not moved:
        print("OK nothing to repair")
        return
    try:
        copy = backup()
    except OSError:
        stop("ما قدرت أحفظ نسخة قبل الإصلاح، فما غيّرت شي. افتح المجلد وجرّب مرة ثانية.", "Could not keep a copy first, so nothing changed.")
    write_file(kept)
    print("OK kept %d, dropped %d, renumbered %d, copy %s" % (len(kept), dropped, moved, copy))


def check():
    text = read_file()
    extra = sorted(f for f in glob.glob("lessons*.md") if f != FILE)
    if text is None:
        print("NONE")
        for f in extra:
            print("COPY %s" % f)
        sys.exit(3 if extra else 0)
    rows, bad = parse(text)
    print("ACTIVE %d" % sum(r["status"] == ACTIVE for r in rows))
    print("CANCELLED %d" % sum(r["status"] == CANCELLED for r in rows))
    issues = 0
    for r in rows:
        if r["stamp"] != stamp_of(r):
            print("EDITED %s" % r["id"])
            issues += 1
    for n, s in bad:
        print("UNREADABLE line %d: %s" % (n, s))
        issues += 1
    ids = [r["id"] for r in rows]
    for rid in sorted({i for i in ids if ids.count(i) > 1}):
        print("UNREADABLE id %s is used twice" % rid)
        issues += 1
    for f in extra:
        print("COPY %s" % f)
        issues += 1
    sys.exit(3 if issues else 0)


def main():
    a = sys.argv[1:]
    if a[:1] == ["check"] and len(a) == 1:
        check()
    elif a[:1] == ["repair"] and len(a) == 1:
        repair()
    elif len(a) == 2 and a[0] in ("add", "cancel", "stamp"):
        {"add": add, "cancel": cancel, "stamp": stamp}[a[0]](a[1])
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
