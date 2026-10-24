"""Profile an Excel (.xlsx) or CSV file before any dashboard is built.

Usage: python3 profile_data.py <file> [--json out.json]
Standard library only, so it runs on any machine. Prints, per sheet:
rows, columns, column types, blanks, exact duplicate rows, negative and zero
numbers, date range, and categories that look like the same value spelled
differently (e.g. "NOON" and "Noon"). The numbers are exact and identical on
every run: the dashboard must match them.
"""
import sys, os, csv, json, re, zipfile, datetime, collections
import xml.etree.ElementTree as ET

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
EPOCH = datetime.datetime(1899, 12, 30)


def col_index(ref):
    letters = re.match(r"[A-Z]+", ref).group(0)
    n = 0
    for ch in letters:
        n = n * 26 + ord(ch) - 64
    return n - 1


def read_xlsx(path):
    z = zipfile.ZipFile(path)
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
            shared.append("".join(t.text or "" for t in si.iter("{%s}t" % NS["m"])))
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    target = {r.get("Id"): r.get("Target") for r in rels}
    date_styles = set()
    if "xl/styles.xml" in z.namelist():
        st = ET.fromstring(z.read("xl/styles.xml"))
        custom = {n.get("numFmtId"): n.get("formatCode", "") for n in st.iter("{%s}numFmt" % NS["m"])}
        xfs = st.find("m:cellXfs", NS)
        if xfs is not None:
            for i, xf in enumerate(xfs.findall("m:xf", NS)):
                fid = xf.get("numFmtId", "0")
                code = custom.get(fid, "")
                if fid in {"14", "15", "16", "17", "22"} or re.search(r"[dy]{2}", code.lower()):
                    date_styles.add(i)
    sheets = {}
    for s in wb.find("m:sheets", NS):
        rid = s.get("{%s}id" % NS["r"])
        t = target[rid].lstrip("/")
        t = t if t.startswith("xl/") else "xl/" + t
        rows = []
        for row in ET.fromstring(z.read(t)).iter("{%s}row" % NS["m"]):
            vals = {}
            for c in row.findall("m:c", NS):
                v = c.find("m:v", NS)
                typ = c.get("t")
                if typ == "inlineStr":
                    val = "".join(x.text or "" for x in c.iter("{%s}t" % NS["m"]))
                elif v is None:
                    val = None
                elif typ == "s":
                    val = shared[int(v.text)]
                elif typ in ("str", "b"):
                    val = v.text
                else:
                    num = float(v.text)
                    if int(c.get("s", "0")) in date_styles:
                        val = (EPOCH + datetime.timedelta(days=num)).date().isoformat()
                    else:
                        val = int(num) if num.is_integer() else num
                vals[col_index(c.get("r"))] = val
            if vals:
                width = max(vals) + 1
                rows.append([vals.get(i) for i in range(width)])
        sheets[s.get("name")] = rows
    return sheets


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.reader(f) if r and not r[0].startswith("#")]
    return {os.path.splitext(os.path.basename(path))[0]: rows}


def fail(ar, en):
    """One clear line for the student instead of a traceback. Exit code 2."""
    print("STOP: %s\n      %s" % (ar, en))
    sys.exit(2)


def load_any(path):
    """Read .xlsx/.xlsm/.csv with a plain message for every common failure."""
    if not os.path.isfile(path):
        fail("ما لقيت الملف: %s. تأكد إنه بمجلد 03-data واسمه صح." % path, "File not found: %s" % path)
    low = path.lower()
    if low.endswith(".xls"):
        fail("هالملف بصيغة Excel القديمة (.xls). افتحه واحفظه كـ .xlsx أو CSV وجرّب مرة ثانية.", "Old .xls format: save as .xlsx or .csv")
    if low.endswith((".numbers", ".ods")):
        fail("صدّر الملف كـ .xlsx أو CSV وجرّب مرة ثانية.", "Export to .xlsx or .csv")
    try:
        if low.endswith((".xlsx", ".xlsm")):
            sheets = read_xlsx(path)
        else:
            sheets = read_csv(path)
    except zipfile.BadZipFile:
        fail("الملف مقفول بكلمة سر أو خربان. افتحه، شيل كلمة السر، واحفظه من جديد كـ .xlsx.", "Password-protected or corrupt workbook")
    except UnicodeDecodeError:
        fail("الملف مش CSV نصي بترميز UTF-8. من Excel: Save As، واختار CSV UTF-8.", "Not a UTF-8 text CSV")
    except (KeyError, ET.ParseError) as e:
        fail("ما قدرت أقرأ الملف (%s). احفظه من جديد من Excel أو Google Sheets كـ .xlsx." % e, "Unreadable workbook structure")
    if not any(rows for rows in sheets.values()):
        fail("الملف فاضي: ما في ولا صف بيانات.", "No data rows in file")
    return sheets


def safe_name(name):
    """Sheet name to a file name. Keeps Arabic letters, so two Arabic sheets never collide."""
    return re.sub(r"[^\w-]+", "-", str(name)).strip("-") or "sheet"


def as_number(v):
    if isinstance(v, (int, float)):
        return v
    if isinstance(v, str):
        try:
            return float(v.replace(",", ""))
        except ValueError:
            return None
    return None


def norm(t):
    return re.sub(r"\s+", " ", t).strip().lower()


def profile(name, rows):
    if not rows:
        return {"sheet": name, "rows": 0}
    header = [str(h).strip() if h is not None else "col_%d" % i for i, h in enumerate(rows[0])]
    body = [r + [None] * (len(header) - len(r)) for r in rows[1:]]
    dup = sum(c - 1 for c in collections.Counter(tuple(r) for r in body).values() if c > 1)
    cols = []
    for i, h in enumerate(header):
        vals = [r[i] for r in body]
        blanks = sum(1 for v in vals if v is None or (isinstance(v, str) and not v.strip()))
        filled = len(vals) - blanks
        nums = [n for n in (as_number(v) for v in vals if v is not None) if n is not None]
        dates = [v for v in vals if isinstance(v, str) and re.fullmatch(r"\d{4}-\d{2}(-\d{2})?", v)]
        info = {"column": h, "blanks": blanks}
        if nums and len(nums) >= 0.8 * filled:
            info.update(type="number", min=min(nums), max=max(nums),
                        negatives=sum(1 for n in nums if n < 0), zeros=sum(1 for n in nums if n == 0))
        elif dates and len(dates) >= 0.8 * filled:
            info.update(type="date", first=min(dates), last=max(dates))
        else:
            distinct = collections.Counter(str(v) for v in vals if v is not None and str(v).strip())
            info.update(type="text", distinct=len(distinct))
            groups = collections.defaultdict(list)
            for t in distinct:
                groups[norm(t)].append(t)
            variants = {k: sorted(v) for k, v in groups.items() if len(v) > 1}
            if variants and len(distinct) <= 60:
                main_form = {k: max(v, key=lambda x: distinct[x]) for k, v in groups.items()}
                info["spelling_variants"] = variants
                info["rows_with_variant_spelling"] = sum(n for t, n in distinct.items()
                                                         if norm(t) in variants and t != main_form[norm(t)])
            if len(distinct) <= 12:
                info["values"] = dict(distinct.most_common())
        cols.append(info)
    return {"sheet": name, "rows": len(body), "columns": len(header), "exact_duplicate_rows": dup, "profile": cols}


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    path = sys.argv[1]
    sheets = load_any(path)
    report = [profile(n, r) for n, r in sheets.items()]
    if "--json" in sys.argv:
        with open(sys.argv[sys.argv.index("--json") + 1], "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=1)
    for s in report:
        print("\n== %s: %s rows, %s columns, %s exact duplicate rows" % (s["sheet"], s["rows"], s.get("columns"), s.get("exact_duplicate_rows")))
        for c in s.get("profile", []):
            line = "  - %s [%s] blanks=%s" % (c["column"], c.get("type"), c["blanks"])
            if c.get("type") == "number":
                line += " min=%s max=%s negatives=%s zeros=%s" % (c["min"], c["max"], c["negatives"], c["zeros"])
            if c.get("type") == "date":
                line += " %s to %s" % (c["first"], c["last"])
            if c.get("type") == "text":
                line += " distinct=%s" % c["distinct"]
            print(line)
            if c.get("spelling_variants"):
                print("      spelling variants: %s rows, %s" % (c["rows_with_variant_spelling"], json.dumps(c["spelling_variants"], ensure_ascii=False)))


if __name__ == "__main__":
    main()
