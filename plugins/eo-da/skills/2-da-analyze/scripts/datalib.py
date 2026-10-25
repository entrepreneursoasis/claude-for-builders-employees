"""Small helpers so every number in an answer is computed, not estimated.

Import from an analysis script you write per question:
    import sys; sys.path.insert(0, "<path to this folder>")
    from datalib import load, num, group, share, ratio, months, trace
Works on the clean CSVs written by 1-da-check (one CSV per sheet). Standard library only.
Clean folder: $DA_CLEAN_DIR if set, otherwise the newest deliverables/working/*-clean-data-* folder.
"""
import csv, os, re, sys, glob, collections

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SKIPPED = collections.Counter()  # non-numeric values group() left out, per column: report them as GAP


def clean_dir():
    if os.environ.get("DA_CLEAN_DIR"):
        return os.environ["DA_CLEAN_DIR"]
    here, found = os.path.abspath("."), []
    for _ in range(4):  # the working folder, or up to three folders above it
        found = sorted(glob.glob(os.path.join(here, "deliverables", "working", "*-clean-data-*")), key=os.path.getmtime)
        if found or os.path.basename(here) == "deliverables":
            found = found or sorted(glob.glob(os.path.join(here, "working", "*-clean-data-*")), key=os.path.getmtime)
        if found:
            break
        here = os.path.dirname(here)
    if not found:
        raise SystemExit("STOP: ما في بيانات نظيفة بـ deliverables/working. شغّل /1-da-check أول.\n      No clean data: run /1-da-check first")
    return found[-1]


def load(sheet, folder=None):
    """Rows of a clean CSV as dicts. Numbers are converted where possible."""
    name = re.sub(r"[^\w-]+", "-", str(sheet)).strip("-") or "sheet"
    path = os.path.join(folder or clean_dir(), name + ".csv")
    if not os.path.isfile(path):
        have = [os.path.basename(p)[:-4] for p in glob.glob(os.path.join(folder or clean_dir(), "*.csv"))]
        raise SystemExit("STOP: ما في ورقة «%s». الموجود: %s" % (sheet, "، ".join(sorted(have))))
    with open(path, encoding="utf-8", newline="") as f:
        return [{k: num(v) for k, v in r.items()} for r in csv.DictReader(f)]


def num(v):
    if v is None or v == "":
        return v
    if isinstance(v, (int, float)):
        return v
    if str(v).strip().lower() in ("nan", "inf", "-inf", "infinity", "-infinity"):
        return v
    try:
        x = float(str(v).replace(",", ""))
        return int(x) if x.is_integer() else x
    except ValueError:
        return v


def group(rows, key, value=lambda r: 1, where=lambda r: True):
    """Sum value(r) per key(r). key and value can be a column name or a function."""
    kf = key if callable(key) else (lambda r: r[key])
    vf = value if callable(value) else (lambda r: r[value])
    out = collections.defaultdict(float)
    for r in rows:
        if where(r):
            v = vf(r)
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                SKIPPED[value if isinstance(value, str) else "value"] += 1
                continue
            out[kf(r)] += v
    return dict(out)


def share(d, digits=1):
    """Percent share of each key, largest first."""
    tot = sum(d.values()) or 1
    return {k: round(100 * v / tot, digits) for k, v in sorted(d.items(), key=lambda x: -x[1])}


def ratio(a, b, digits=2):
    """a[k] / b[k] for keys present in both."""
    return {k: round(a[k] / b[k], digits) for k in b if k in a and b[k]}


def months(rows, date_col):
    """YYYY-MM months. A date that is not ISO counts in SKIPPED: run /1-da-check to convert text dates."""
    out = set()
    for r in rows:
        v = str(r.get(date_col) or "")
        if re.match(r"^\d{4}-\d{2}", v):
            out.add(v[:7])
        elif v:
            SKIPPED[date_col] += 1
    return sorted(out)


def report_skipped():
    """Call at the end of an analysis script: one GAP line per column with values left out."""
    for col, n in SKIPPED.items():
        print("GAP: %d values in %s were not numbers or dates and were left out" % (n, col), file=sys.stderr)


def trace(sheet, filt, n):
    """One line saying where a number comes from, for the answer's source column."""
    return "%s, %s, %s rows" % (sheet, filt, n)
