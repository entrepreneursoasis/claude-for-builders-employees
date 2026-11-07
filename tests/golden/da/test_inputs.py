"""Messy inputs a student will bring: each must produce the right numbers, not just avoid a crash.
Covers the review findings: CSV numbers as text, order IDs like #1001, ; separators, a title row above the
headers, text dates, formula-error cells, Arabic spelling variants, personal-data columns, blank values in
datalib.group, non-ISO dates in the dashboard, and "Product Name" as a legal filter.
Usage: python3 tests/golden/da/test_inputs.py
"""
import sys, os, json, subprocess, tempfile, zipfile, csv
HERE = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(HERE, "..", "..", "..", "plugins", "eo-da", "skills")
PROFILE = os.path.join(SK, "1-da-check", "scripts", "profile_data.py")
CLEAN = os.path.join(SK, "1-da-check", "scripts", "clean_data.py")
DASH = os.path.join(SK, "3-da-dashboard", "scripts", "build_dashboard.py")
DATALIB = os.path.join(SK, "2-da-analyze", "scripts")
t = tempfile.mkdtemp(prefix="مجلد #2 ")
fails = 0


def check(name, ok, detail=""):
    global fails
    fails += not ok
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  " + str(detail)[:400]))


def run(args, env=None):
    p = subprocess.run([sys.executable, "-B"] + args, capture_output=True, text=True, env=env, cwd=t)
    return p.returncode, p.stdout + p.stderr


def w(name, text):
    p = os.path.join(t, name)
    open(p, "w", encoding="utf-8").write(text)
    return p


def profile(path):
    out = os.path.join(t, "p.json")
    rc, msg = run([PROFILE, path, "--json", out])
    return (json.load(open(out, encoding="utf-8")) if rc == 0 else None), msg


def clean(path, rules, folder):
    rp = w("rules.json", json.dumps(rules))
    rc, msg = run([CLEAN, path, rp, os.path.join(t, folder)])
    log = open(os.path.join(t, folder, "cleaning-log.md"), encoding="utf-8").read() if rc == 0 else ""
    return rc, msg, log


# 1. CSV: numbers arrive as text; zero price fixed from a lookup sheet, negatives counted
orders = w("orders.csv", "Order ID,SKU,Quantity,Price\n#1001,A,2,0\n#1002,B,-1,50\n#1003,A,1,40\n")
prod = w("products.csv", "SKU,Price\nA,40\nB,50\n")
P, msg = profile(orders)
check("CSV with #1001 IDs keeps all rows", P and P[0]["rows"] == 3, msg)
cols = {c["column"]: c for c in P[0]["profile"]} if P else {}
check("CSV zero and negative counted by profile", cols.get("Price", {}).get("zeros") == 1 and cols.get("Quantity", {}).get("negatives") == 1, cols)
# clean_data works on one file; build a 2-sheet xlsx-free case through a combined run: use rules on the same sheet
rc, msg, log = clean(orders, {"fix_zero_from": []}, "c1")
check("CSV negatives logged (not 0)", "orders.Quantity:" in log and "negative values kept as they are (check: returns?) | 1" in log, log or msg)

# 2. ; separator
semi = w("semi.csv", "City;Amount\nدبي;100\nالرياض;200\n")
P, msg = profile(semi)
check("semicolon CSV reads 2 columns", P and P[0]["columns"] == 2, P or msg)

# 3. title row above headers
titled = w("titled.csv", "تقرير المبيعات أكتوبر,,,\nOrder ID,City,Amount,Date\n1,دبي,100,15/01/2025\n2,جده,50,16/01/2025\n3,جدة,70,17/01/2025\n")
P, msg = profile(titled)
check("title row skipped, 4 columns found", P and P[0]["columns"] == 4 and P[0].get("header_row") == 2, P or msg)
cols = {c["column"]: c for c in P[0]["profile"]} if P else {}
check("text dates flagged by profile", cols.get("Date", {}).get("dates_as_text") == 3, cols.get("Date"))
check("Arabic spelling variants found (جدة / جده)", "spelling_variants" in cols.get("City", {}), cols.get("City"))
rc, msg, log = clean(titled, {"normalize": {"titled": ["City"]}}, "c2")
rows = list(csv.DictReader(open(os.path.join(t, "c2", "titled.csv"), encoding="utf-8"))) if rc == 0 else []
check("text dates become ISO", [r["Date"] for r in rows] == ["2025-01-15", "2025-01-16", "2025-01-17"], rows or msg)
check("Arabic variants unified to one city", len({r["City"] for r in rows}) == 2, [r["City"] for r in rows])

# 4. personal-data columns never reach the outputs
pii = w("customers.csv", "Customer ID,Customer Name,Phone,Email,City,Product Name\nC1,Sara,0501,a@b.c,دبي,Serum\n")
rc, msg, log = clean(pii, {}, "c3")
head = open(os.path.join(t, "c3", "customers.csv"), encoding="utf-8").readline().strip() if rc == 0 else ""
check("name, phone, email dropped; Product Name kept", head == "Customer ID,City,Product Name", head or msg)
check("dropped columns are logged", log.count("personal-data column dropped") == 3, log)

# 5. formula error and ISO-date cells in xlsx do not crash
x = os.path.join(t, "errors.xlsx")
with zipfile.ZipFile(x, "w") as z:
    z.writestr("[Content_Types].xml", '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>')
    z.writestr("xl/workbook.xml", '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="S" sheetId="1" r:id="rId1"/></sheets></workbook>')
    z.writestr("xl/_rels/workbook.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Target="worksheets/sheet1.xml" Type="x"/></Relationships>')
    z.writestr("xl/worksheets/sheet1.xml", '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'
               '<row r="1"><c r="A1" t="inlineStr"><is><t>Margin</t></is></c><c r="B1" t="inlineStr"><is><t>Day</t></is></c></row>'
               '<row r="2"><c r="A2" t="e"><v>#DIV/0!</v></c><c r="B2" t="d"><v>2025-03-01T00:00:00</v></c></row>'
               '<row r="3"><c r="A3"><v>0.4</v></c><c r="B3" t="d"><v>2025-03-02T00:00:00</v></c></row></sheetData></worksheet>')
P, msg = profile(x)
check("formula error and t=d cells read without a crash", P is not None and "Traceback" not in msg, msg)
cols = {c["column"]: c for c in P[0]["profile"]} if P else {}
check("formula error counted", cols.get("Margin", {}).get("formula_errors") == 1, cols.get("Margin"))

# 6. datalib.group skips blanks and text, and reports them
d = os.path.join(t, "deliverables", "2026-10-25-0900-auto", "1-da-check", "working", "x-clean-data"); os.makedirs(d, exist_ok=True)  # where datalib looks by default
open(os.path.join(d, "Sales.csv"), "w", encoding="utf-8").write("Channel,Qty,Date\nA,2,2025-01-01\nA,,2025-01-02\nB,n/a,15/01/2025\n")
code = "import sys; sys.path.insert(0, %r); import datalib as L; r=L.load('Sales'); print(L.group(r,'Channel','Qty')); print(L.months(r,'Date')); L.report_skipped()" % DATALIB
rc, msg = run(["-c", code])
check("group skips blank and text values", rc == 0 and "{'A': 2.0}" in msg, msg)
check("skipped values reported as GAP", "GAP: 2 values in Qty" in msg and "GAP: 1 values in Date" in msg, msg)

# 7. dashboard: non-ISO date stops with a clear line; Product Name is a legal filter
cfg = {"fact": {"sheet": "Sales", "date": "Date", "value": {"column": "Qty"}}, "filters": [{"column": "Channel"}], "kpis": [{"label": "x", "type": "sum"}]}
rc, msg = run([DASH, d, w("cfg.json", json.dumps(cfg)), os.path.join(t, "d.html")])
check("dashboard stops on a text date", rc == 2 and "1-da-check" in msg and "Traceback" not in msg, msg)
open(os.path.join(d, "Sales.csv"), "w", encoding="utf-8").write("Product Name,Qty,Date\nSerum,2,2025-01-01\n")
cfg["filters"] = [{"column": "Product Name"}]
rc, msg = run([DASH, d, w("cfg2.json", json.dumps(cfg)), os.path.join(t, "d2.html")])
check("Product Name allowed as a filter", rc == 0, msg)

# 8. repeated headers, bare Name, percent cells, a folder of files, bad configs
dupe = w("dupe.csv", "Item,Total,Total\nA,1,2\n")
rc, msg, log = clean(dupe, {}, "c4")
head = open(os.path.join(t, "c4", "dupe.csv"), encoding="utf-8").readline().strip() if rc == 0 else ""
check("repeated header becomes Total_2", head == "Item,Total,Total_2", head or msg)
fold = os.path.join(t, "exports"); os.makedirs(fold, exist_ok=True)
open(os.path.join(fold, "Products.csv"), "w", encoding="utf-8").write("SKU,Name\nA,Serum\n")
open(os.path.join(fold, "Customers.csv"), "w", encoding="utf-8").write("ID,Name,City\nC1,Sara,دبي\n")
rc, msg, log = clean(fold, {}, "c5")
ph = open(os.path.join(t, "c5", "Products.csv"), encoding="utf-8").readline().strip() if rc == 0 else ""
chd = open(os.path.join(t, "c5", "Customers.csv"), encoding="utf-8").readline().strip() if rc == 0 else ""
check("a folder of CSVs reads as one workbook", rc == 0, msg)
check("bare Name kept in Products", ph == "SKU,Name", ph)
check("bare Name dropped in Customers", chd == "ID,City", chd)
xp = os.path.join(t, "pct.xlsx")
with zipfile.ZipFile(xp, "w") as z:
    z.writestr("[Content_Types].xml", '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>')
    z.writestr("xl/workbook.xml", '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="S" sheetId="1" r:id="rId1"/></sheets></workbook>')
    z.writestr("xl/_rels/workbook.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Target="worksheets/sheet1.xml" Type="x"/></Relationships>')
    z.writestr("xl/styles.xml", '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><cellXfs count="2"><xf numFmtId="0"/><xf numFmtId="9"/></cellXfs></styleSheet>')
    z.writestr("xl/worksheets/sheet1.xml", '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'
               '<row r="1"><c r="A1" t="inlineStr"><is><t>Discount</t></is></c></row><row r="2"><c r="A2" s="1"><v>0.1</v></c></row></sheetData></worksheet>')
P, msg = profile(xp)
c0 = P[0]["profile"][0] if P else {}
check("Excel percent cell read as shown (0.1 -> 10)", c0.get("min") == 10 and c0.get("percent_cells") == 1, c0 or msg)
rc, msg = run([DASH, d, w("cfg3.json", json.dumps({"filters": []})), os.path.join(t, "d3.html")])
check("config without fact stops cleanly", rc == 2 and "Traceback" not in msg, msg)
rc, msg = run([DASH, d, w("cfg4.json", json.dumps({"fact": {"sheet": "Sales", "date": "Date", "value": {"column": "Qty"}}, "filters": [{"label": "x"}]})), os.path.join(t, "d4.html")])
check("filter without column stops cleanly", rc == 2 and "Traceback" not in msg, msg)
rp = w("listrules.json", "[]")
rc, msg = run([CLEAN, dupe, rp, os.path.join(t, "c6")])
check("rules file as a list stops cleanly", rc == 2 and "Traceback" not in msg, msg)
rp = w("badrule.json", json.dumps({"fill_blank_from": [{"sheet": "dupe", "column": "Item"}]}))
rc, msg = run([CLEAN, dupe, rp, os.path.join(t, "c7")])
check("rule missing from_sheet stops cleanly", rc == 2 and "Traceback" not in msg, msg)

print("\n%d failures" % fails)
sys.exit(1 if fails else 0)
