"""Apply written cleaning rules to an .xlsx or .csv and save clean CSVs plus a log.

Usage: python3 clean_data.py <file> <rules.json> <out_dir>
Standard library only. Every change is counted and written to <out_dir>/cleaning-log.md,
so nothing is cleaned silently. Rules file (all keys optional):
{
  "dedupe": ["Sales"],                                   # drop exact duplicate rows
  "normalize": {"Sales": ["Channel"]},                   # trim + map spelling variants to the most common form
  "fill_blank_from": [{"sheet": "Sales", "column": "City", "from_sheet": "Customers", "key": "Customer ID"}],
  "fix_zero_from":   [{"sheet": "Sales", "column": "Unit Price (AED)", "from_sheet": "Products", "key": "SKU"}],
  "blank_to": {"Sales": {"City": "Unknown"}}             # whatever is still blank after fill
}
Negative numbers are never changed: they are counted and kept (they are often returns).
"""
import sys, os, csv, json, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from profile_data import load_any, fail, safe_name


def norm(t):
    return re.sub(r"\s+", " ", str(t)).strip().lower()


def blank(v):
    return v is None or (isinstance(v, str) and not v.strip())


def to_tables(sheets):
    out = {}
    for name, rows in sheets.items():
        if not rows:
            out[name] = ([], [])
            continue
        h = [str(x).strip() if x is not None else "col_%d" % i for i, x in enumerate(rows[0])]
        out[name] = (h, [list(r) + [None] * (len(h) - len(r)) for r in rows[1:]])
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
        log.append(("%s: exact duplicate rows removed" % name, len(rows) - len(keep)))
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
            log.append(("%s.%s: spellings unified (%d values left)" % (name, c, len(set(canon.values()))), changed))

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
        log.append(("%s.%s: blanks filled from %s" % (rule["sheet"], rule["column"], rule["from_sheet"]), filled))

    for rule in rules.get("fix_zero_from", []):
        h, rows = table(rule["sheet"])
        fh, frows = table(rule["from_sheet"])
        i, k = col(h, rule["column"], rule["sheet"]), col(h, rule["key"], rule["sheet"])
        fi, fk = col(fh, rule.get("from_column", rule["column"]), rule["from_sheet"]), col(fh, rule["key"], rule["from_sheet"])
        lookup = {r[fk]: r[fi] for r in frows}
        fixed = 0
        for r in rows:
            if r[i] == 0 and lookup.get(r[k]) not in (None, 0):
                r[i] = lookup[r[k]]
                fixed += 1
        log.append(("%s.%s: zero values replaced from %s" % (rule["sheet"], rule["column"], rule["from_sheet"]), fixed))

    for name, cols in rules.get("blank_to", {}).items():
        h, rows = table(name)
        for c, val in cols.items():
            i = col(h, c, name)
            n = 0
            for r in rows:
                if blank(r[i]):
                    r[i] = val
                    n += 1
            log.append(("%s.%s: still blank, set to %s" % (name, c, val), n))

    for name, (h, rows) in T.items():
        for i, c in enumerate(h):
            neg = sum(1 for r in rows if isinstance(r[i], (int, float)) and r[i] < 0)
            if neg:
                log.append(("%s.%s: negative values kept as they are (check: returns?)" % (name, c), neg))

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
