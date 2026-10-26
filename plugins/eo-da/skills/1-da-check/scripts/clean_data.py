"""Apply written cleaning rules to an .xlsx or .csv and save clean CSVs plus a log.

Usage: python3 clean_data.py <file> <rules.json> <out_dir>
Standard library only. Every change is counted and written to <out_dir>/cleaning-log.md,
so nothing is cleaned silently. Rules file (all keys optional):
{
  "dedupe": ["Work Orders"],                             # drop exact duplicate rows
  "normalize": {"Work Orders": ["Channel"]},             # trim + map spelling variants to the most common form
  "fill_blank_from": [{"sheet": "Work Orders", "column": "City", "from_sheet": "Clients", "key": "Client ID"}],
  "fix_zero_from":   [{"sheet": "Work Orders", "column": "Unit Price (AED)", "from_sheet": "Services", "key": "Service Code"}],
  "blank_to": {"Work Orders": {"City": "Unknown"}}       # whatever is still blank after fill
}
Negative numbers are never changed: they are counted and kept (they are often returns).
Always, without a rule: columns that hold personal data (names, emails, phones, national IDs, passports, IBANs) are dropped; customer or order codes like C1001 stay from the
outputs, and dates written as text (15/01/2025, 2025/1/15) become ISO (2025-01-15). Both are logged.
"""
import sys, os, csv, json, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from profile_data import load_any, fail, safe_name, header_index, as_number, ar_fold, is_private, unique_headers


def norm(t):
    return ar_fold(re.sub(r"\s+", " ", str(t)).strip().lower())


def is_zero(v):
    return as_number(v) == 0 if not blank(v) else False


def is_negative(v):
    n = as_number(v) if not blank(v) else None
    return n is not None and n < 0


TEXT_DATE = re.compile(r"^(\d{1,4})[/.-](\d{1,2})[/.-](\d{1,4})$")


def date_order(values):
    """d/m/Y is the Gulf default; m/d/Y only if a middle part is over 12 and no first part is."""
    firsts = [int(m.group(1)) for m in values if len(m.group(1)) <= 2]
    seconds = [int(m.group(2)) for m in values if len(m.group(1)) <= 2]
    if any(x > 12 for x in seconds) and not any(x > 12 for x in firsts):
        return "mdy"
    return "dmy"


def to_iso(m, order):
    a, b, c = m.groups()
    if len(a) == 4:
        y, mo, d = a, b, c
    else:
        d, mo, y = (a, b, c) if order == "dmy" else (b, a, c)
        if len(y) == 2:
            y = "20" + y
    try:
        return "%04d-%02d-%02d" % (int(y), int(mo), int(d))
    except ValueError:
        return None


def blank(v):
    return v is None or (isinstance(v, str) and not v.strip())


def to_tables(sheets):
    out = {}
    for name, rows in sheets.items():
        if not rows:
            out[name] = ([], [])
            continue
        hi = header_index(rows)
        h = [str(x).strip() if x is not None and str(x).strip() else "col_%d" % i for i, x in enumerate(rows[hi])]
        width = max(len(h), max((len(r) for r in rows), default=0))
        h += ["col_%d" % i for i in range(len(h), width)]
        out[name] = (unique_headers(h), [list(r) + [None] * (width - len(r)) for r in rows[hi + 1:]])
    return out


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(1)
    path, rules_path, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]
    try:
        rules = json.load(open(rules_path, encoding="utf-8"))
    except (OSError, ValueError) as e:
        fail("ملف قواعد التنظيف مش مقروء: %s" % e, "Rules file unreadable")
    if not isinstance(rules, dict):
        fail("ملف القواعد لازم يكون {...} بمفاتيح dedupe و normalize ... (شوف أول السكربت).", "Rules must be a JSON object")
    for kind in ("fill_blank_from", "fix_zero_from"):
        for rule in rules.get(kind, []):
            missing = [k for k in ("sheet", "column", "from_sheet", "key") if not isinstance(rule, dict) or k not in rule]
            if missing:
                fail("قاعدة %s ناقصها: %s" % (kind, "، ".join(missing)), "Rule %s missing keys" % kind)
    T = to_tables(load_any(path))
    log = []

    def table(name):
        if name not in T:
            fail("ما في ورقة اسمها «%s». الأوراق الموجودة: %s" % (name, "، ".join(T)), "Unknown sheet: %s" % name)
        return T[name]

    def col(h, name, sheet):
        if name not in h:
            fail("ما في عمود اسمه «%s» بورقة «%s». الأعمدة: %s" % (name, sheet, "، ".join(h)), "Unknown column: %s" % name)
        return h.index(name)

    for name in rules.get("dedupe", []):
        h, rows = table(name)
        seen, keep = set(), []
        for r in rows:
            k = tuple(r)
            if k in seen:
                continue
            seen.add(k)
            keep.append(r)
        log.append(("%s: حذف الصفوف المكررة · exact duplicate rows removed" % name, len(rows) - len(keep)))
        T[name] = (h, keep)

    for name, cols in rules.get("normalize", {}).items():
        h, rows = table(name)
        for c in cols:
            i = col(h, c, name)
            counts = collections.Counter(r[i] for r in rows if not blank(r[i]))
            canon = {}
            for v, n in counts.most_common():
                canon.setdefault(norm(v), str(v).strip())
            changed = 0
            for r in rows:
                if not blank(r[i]):
                    new = canon[norm(r[i])]
                    if new != r[i]:
                        changed += 1
                        r[i] = new
            log.append(("%s.%s: توحيد التهجئة، باقي %d قيم · spellings unified (%d values left)" % (name, c, len(set(canon.values())), len(set(canon.values()))), changed))

    for rule in rules.get("fill_blank_from", []):
        h, rows = table(rule["sheet"])
        fh, frows = table(rule["from_sheet"])
        i, k = col(h, rule["column"], rule["sheet"]), col(h, rule["key"], rule["sheet"])
        fi, fk = col(fh, rule.get("from_column", rule["column"]), rule["from_sheet"]), col(fh, rule["key"], rule["from_sheet"])
        lookup = {r[fk]: r[fi] for r in frows}
        filled = 0
        for r in rows:
            if blank(r[i]) and not blank(lookup.get(r[k])):
                r[i] = lookup[r[k]]
                filled += 1
        log.append(("%s.%s: تعبئة الفراغات من %s · blanks filled from %s" % (rule["sheet"], rule["column"], rule["from_sheet"], rule["from_sheet"]), filled))

    for rule in rules.get("fix_zero_from", []):
        h, rows = table(rule["sheet"])
        fh, frows = table(rule["from_sheet"])
        i, k = col(h, rule["column"], rule["sheet"]), col(h, rule["key"], rule["sheet"])
        fi, fk = col(fh, rule.get("from_column", rule["column"]), rule["from_sheet"]), col(fh, rule["key"], rule["from_sheet"])
        lookup = {r[fk]: r[fi] for r in frows}
        fixed = 0
        for r in rows:
            if is_zero(r[i]) and as_number(lookup.get(r[k])) not in (None, 0):
                r[i] = lookup[r[k]]
                fixed += 1
        log.append(("%s.%s: تصحيح القيم الصفرية من %s · zero values replaced from %s" % (rule["sheet"], rule["column"], rule["from_sheet"], rule["from_sheet"]), fixed))

    for name, cols in rules.get("blank_to", {}).items():
        h, rows = table(name)
        for c, val in cols.items():
            i = col(h, c, name)
            n = 0
            for r in rows:
                if blank(r[i]):
                    r[i] = val
                    n += 1
            log.append(("%s.%s: لسا فاضي، صار %s · still blank, set to %s" % (name, c, val, val), n))

    for name, (h, rows) in T.items():
        for i, c in enumerate(h):
            neg = sum(1 for r in rows if is_negative(r[i]))
            if neg:
                log.append(("%s.%s: قيم سالبة انتركت زي ما هي (مرتجعات أو إلغاءات؟) · negative values kept as they are (check: returns?)" % (name, c), neg))

    # always: personal-data columns out, text dates to ISO
    for name, (h, rows) in list(T.items()):
        keep = [i for i, c in enumerate(h) if not is_private(c, name, h)]
        for i, c in enumerate(h):
            if i not in keep:
                log.append(("%s.%s: عمود بيانات شخصية انشال من المخرجات · personal-data column dropped from the outputs" % (name, c), len(rows)))
        h2 = [h[i] for i in keep]
        rows2 = [[r[i] for i in keep] for r in rows]
        for i, c in enumerate(h2):
            ms = [TEXT_DATE.match(str(r[i]).strip()) for r in rows2 if not blank(r[i])]
            iso_already = all(re.match(r"^\d{4}-\d{2}-\d{2}$", str(r[i]).strip()) for r in rows2 if not blank(r[i]))
            if ms and all(ms) and not iso_already:
                order = date_order(ms)
                changed = bad = 0
                for r in rows2:
                    if blank(r[i]):
                        continue
                    iso = to_iso(TEXT_DATE.match(str(r[i]).strip()), order)
                    if iso:
                        changed += iso != r[i]
                        r[i] = iso
                    else:
                        bad += 1
                log.append(("%s.%s: تواريخ مكتوبة كنص صارت YYYY-MM-DD (%s) · text dates turned into YYYY-MM-DD" % (name, c, "يوم/شهر" if order == "dmy" else "شهر/يوم"), changed))
                if bad:
                    log.append(("%s.%s: تواريخ ما انقرت، انتركت (GAP) · dates that could not be read" % (name, c), bad))
        T[name] = (h2, rows2)

    os.makedirs(out_dir, exist_ok=True)
    for name, (h, rows) in T.items():
        with open(os.path.join(out_dir, safe_name(name) + ".csv"), "w", encoding="utf-8", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(h)
            wr.writerows(rows)
    with open(os.path.join(out_dir, "cleaning-log.md"), "w", encoding="utf-8") as f:
        f.write("# سجل التنظيف\n\n| الخطوة | عدد الصفوف |\n|---|---|\n")
        for step, n in log:
            f.write("| %s | %s |\n" % (step, n))
        f.write("\n| الورقة | الصفوف بعد التنظيف |\n|---|---|\n")
        for name, (h, rows) in T.items():
            f.write("| %s | %s |\n" % (name, len(rows)))
    for step, n in log:
        print("%6s  %s" % (n, step))
    print("clean CSVs and cleaning-log.md written to", out_dir)


if __name__ == "__main__":
    main()
