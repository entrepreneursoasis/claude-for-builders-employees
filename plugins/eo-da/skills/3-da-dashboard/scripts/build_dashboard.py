"""Build one self-contained, filterable Arabic dashboard (HTML) from the clean CSVs of 1-da-check.

Usage: python3 build_dashboard.py <clean_dir> <config.json> <out.html>
Standard library only. No CDN, no internet needed: charts are drawn as SVG by plain JavaScript.
The config (written by Claude from the brief) says which sheet is the fact table, how one row's value
is computed, which columns are filters, the KPIs, the sections and their questions. Full spec and an
example: ../references/dashboard-config.md. Every number in the file is recomputed in the browser when
a filter changes; tables from the analysis are marked as not filterable.
"""
import sys, os, csv, json, re

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "references", "template.html")
# same list as 1-da-check/profile_data.py: "Product Name" or «اسم المنتج» are fine, a customer's name is not
PRIVATE = re.compile(r"^(customer|client|contact|full|first|last)\s*_?name$|e-?mail|phone|mobile|whatsapp|"
                     r"national.?id|passport|iban|card.?number|اسم العميل|اسم الزبون|اسم الزبونة|"
                     r"ايميل|إيميل|البريد|جوال|هاتف|موبايل|واتساب|هوية|جواز|آيبان", re.I)
BARE_NAME = re.compile(r"^(name|الاسم|اسم)$", re.I)
PEOPLE_SHEET = re.compile(r"customer|client|contact|lead|member|عميل|عملاء|زبون|زبائن|مشترك", re.I)


def is_private(column, sheet="", header=()):
    if PRIVATE.search(column):
        return True
    return bool(BARE_NAME.match(column.strip())) and (bool(PEOPLE_SHEET.search(sheet)) or any(PRIVATE.search(h) for h in header))
MAX_ROWS = 100000


def stop(ar, en):
    print("STOP: %s\n      %s" % (ar, en))
    sys.exit(2)


def safe_name(name):
    return re.sub(r"[^\w-]+", "-", str(name)).strip("-") or "sheet"


def num(v):
    try:
        return float(str(v).replace(",", ""))
    except (TypeError, ValueError):
        return 0.0


def read(clean_dir, sheet):
    path = os.path.join(clean_dir, safe_name(sheet) + ".csv")
    if not os.path.isfile(path):
        stop("ما في ورقة «%s» بالبيانات النظيفة (%s)." % (sheet, clean_dir), "Missing sheet CSV: %s" % path)
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def need(row, col, sheet):
    if col not in row:
        stop("ما في عمود «%s» بورقة «%s». الأعمدة: %s" % (col, sheet, "، ".join(row)), "Unknown column: %s" % col)


def value_of(r, spec):
    if "column" in spec:
        return num(r[spec["column"]])
    v = 1.0
    for c in spec.get("multiply", []):
        v *= num(r[c])
    if spec.get("discount_pct"):
        v *= 1 - num(r[spec["discount_pct"]]) / 100  # 10 means 10%
    if spec.get("discount_fraction"):
        v *= 1 - num(r[spec["discount_fraction"]])  # 0.1 means 10%
    return v


def quality_rows(clean_dir):
    path = os.path.join(clean_dir, "cleaning-log.md")
    out = []
    if os.path.isfile(path):
        for line in open(path, encoding="utf-8"):
            m = re.match(r"\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|", line)
            if m and ":" in m.group(1):
                out.append([m.group(1), int(m.group(2))])
    return out


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(1)
    clean_dir, cfg_path, out = sys.argv[1:4]
    try:
        cfg = json.load(open(cfg_path, encoding="utf-8"))
    except (OSError, ValueError) as e:
        stop("ملف إعداد اللوحة مش مقروء: %s" % e, "Config unreadable")
    if not isinstance(cfg, dict) or not isinstance(cfg.get("fact"), dict):
        stop("ملف الإعداد لازم فيه \"fact\" (شوف references/dashboard-config.md).", "Config needs a fact block")
    fact = cfg["fact"]
    missing = [k for k in ("sheet", "date", "value") if k not in fact]
    if missing:
        stop("\"fact\" ناقصه: %s" % "، ".join(missing), "fact missing keys")
    for k in cfg.get("kpis") or []:
        key = {"distinct": "order_id", "avg_per": "order_id", "units": "units"}.get(k.get("type") if isinstance(k, dict) else None)
        if key and not fact.get(key):
            stop("المؤشر «%s» بيحتاج \"%s\" بـ \"fact\": بدونه بيطلع صفر." % (k.get("label", k.get("type")), key), "KPI needs fact.%s" % key)
    rows = read(clean_dir, fact["sheet"])
    if not rows:
        stop("ورقة «%s» فاضية." % fact["sheet"], "Fact sheet is empty")
    if len(rows) > MAX_ROWS:
        stop("الورقة فيها أكثر من %d صف. قصّر الفترة بالإعداد (from) وجرّب." % MAX_ROWS, "Too many rows")
    first = rows[0]
    for c in [fact["date"]] + [c for c in fact["value"].get("multiply", [])] + [fact["value"].get("column"), fact["value"].get("discount_pct"), fact["value"].get("discount_fraction"), fact.get("order_id"), fact.get("units")]:
        if c:
            need(first, c, fact["sheet"])

    dims, lookups = [], []
    for d in cfg.get("filters", [])[:3]:
        if not isinstance(d, dict) or not d.get("column"):
            stop("كل فلتر لازم فيه \"column\".", "Filter needs a column")
        col = d["column"]
        src = d.get("from_sheet") or fact["sheet"]
        if is_private(col, src, list((read(clean_dir, src)[0] if d.get("from_sheet") else first).keys())):
            stop("العمود «%s» شكله بيانات شخصية، وما بيدخل اللوحة." % col, "Personal-data column refused: %s" % col)
        if d.get("from_sheet"):
            other = read(clean_dir, d["from_sheet"])
            need(other[0], col, d["from_sheet"]); need(other[0], d["key"], d["from_sheet"]); need(first, d["key"], fact["sheet"])
            lookups.append({r[d["key"]]: r[col] for r in other})
        else:
            need(first, col, fact["sheet"])
            lookups.append(None)
        dims.append({"label": d.get("label", col), "column": col, "key": d.get("key")})

    months, dvals, orders = [], [[] for _ in dims], {}
    idx = lambda lst, v: lst.index(v) if v in lst else (lst.append(v) or len(lst) - 1)
    data, total = [], 0.0
    for r in rows:
        m = str(r[fact["date"]])[:7]
        if not re.match(r"^\d{4}-\d{2}$", m):
            stop("التاريخ «%s» بعمود «%s» مش بصيغة YYYY-MM-DD. شغّل /1-da-check عشان يحوّل التواريخ." % (r[fact["date"]], fact["date"]),
                 "Date not ISO: run 1-da-check first")
        if fact.get("from") and m < fact["from"]:
            continue
        rec = [idx(months, m)]
        for i, d in enumerate(dims):
            v = lookups[i].get(r[d["key"]], "GAP") if lookups[i] is not None else r[d["column"]]
            rec.append(idx(dvals[i], v or "GAP"))
        val = value_of(r, fact["value"])
        total += val
        rec.append(round(val, 2))
        rec.append(round(num(r[fact["units"]]), 2) if fact.get("units") else 0)
        rec.append(orders.setdefault(r[fact["order_id"]], len(orders)) if fact.get("order_id") else -1)
        data.append(rec)
    # months sorted, remap
    order = sorted(range(len(months)), key=lambda i: months[i])
    remap = {old: new for new, old in enumerate(order)}
    months = [months[i] for i in order]
    for rec in data:
        rec[0] = remap[rec[0]]

    payload = {
        "cfg": {k: cfg.get(k) for k in ("title", "reader", "decision", "period", "updated", "currency", "assumptions",
                                         "kpis", "sections", "tables", "alerts", "gaps", "colors", "lang")},
        "dims": [{"label": d["label"], "values": dvals[i]} for i, d in enumerate(dims)],
        "months": months,
        "rows": data,
        "quality": quality_rows(clean_dir),
        "total": round(total, 2),
    }
    html = open(TEMPLATE, encoding="utf-8").read()
    blob = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = html.replace("/*__DATA__*/null", blob)
    font = os.path.join(HERE, "..", "assets", "cairo.css")
    if os.path.isfile(font):  # the page keeps its look with no internet
        html = html.replace("</head>", "<style>%s</style></head>" % open(font, encoding="utf-8").read(), 1)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, "w", encoding="utf-8").write(html)
    print("dashboard written: %s" % out)
    print("rows=%d months=%d total=%s (must match the analysis)" % (len(data), len(months), round(total)))


if __name__ == "__main__":
    main()
