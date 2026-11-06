"""Write the weekly tracker as a real .xlsx (right-to-left, status colours, status dropdown) from a JSON file.

Usage: python3 make_tracker.py <rows.json> <out.xlsx>
Standard library only. rows.json is a list of objects with these keys (all text, empty allowed):
  workstream, owner, status, blocker, since, days_stuck, last_update, next_step, decision, source
status: ما بدأ · شغّال · بانتظار قرارك · متوقف · خطر · خلص · ما في تحديث موثق (with or without shadda). Any other
status is kept as written, without a colour, and listed in one warning line.
Sheet name and headers are Arabic; open it in Excel or Google Sheets.
"""
import sys, os, re, json, zipfile
from xml.sax.saxutils import escape

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

COLS = [("workstream", "المسار", 22), ("owner", "المسؤول", 14), ("status", "الحالة", 16), ("blocker", "العائق", 34),
        ("since", "متوقف من", 12), ("days_stuck", "أيام التوقف", 11), ("last_update", "آخر تحديث", 36),
        ("next_step", "الخطوة الجاية", 30), ("decision", "قرار مطلوب منك", 28), ("source", "المصدر", 36)]
STATUS = ["ما بدأ", "شغّال", "بانتظار قرارك", "متوقف", "خطر", "خلص", "ما في تحديث موثق"]
# fill colours per status (light, readable with black text); style ids start at 2
FILL = {"ما بدأ": "FFE5E7EB", "بانتظار قرارك": "FFE9D5FF", "شغّال": "FFDBEAFE", "متوقف": "FFFECACA", "خطر": "FFFDE68A", "خلص": "FFD1FAE5", "ما في تحديث موثق": "FFE5E7EB"}


def stop(ar, en):
    print("STOP: %s\n      %s" % (ar, en))
    sys.exit(2)


def col_letter(i):
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


BAD_XML = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]")  # text from .docx can carry these; Excel rejects them


def cell(ref, text, style=0):
    t = escape(BAD_XML.sub(" ", str(text if text is not None else "")))
    return '<c r="%s" t="inlineStr" s="%d"><is><t xml:space="preserve">%s</t></is></c>' % (ref, style, t)


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    try:
        rows = json.load(open(sys.argv[1], encoding="utf-8"))
    except (OSError, ValueError) as e:
        stop("ملف الصفوف مش مقروء: %s" % e, "rows.json unreadable")
    if not isinstance(rows, list) or not rows:
        stop("ملف الصفوف فاضي. لازم يكون قائمة مسارات.", "rows.json must be a non-empty list")
    fold = lambda t: re.sub(r"[\u064B-\u0652\u0640]", "", str(t or "")).strip()
    canon = {fold(x): x for x in STATUS}
    unknown = []
    for r in rows:
        if not isinstance(r, dict):
            stop("كل صف لازم يكون {workstream, owner, status, ...}.", "Each row must be an object")
        f = fold(r.get("status"))
        if f in canon:
            r["status"] = canon[f]
        else:
            unknown.append(r.get("status") or "(فاضي)")
    status_style = {s: 2 + i for i, s in enumerate(STATUS)}

    xml_rows = ['<row r="1">' + "".join(cell(col_letter(i) + "1", h, 1) for i, (_, h, _) in enumerate(COLS)) + "</row>"]
    for n, r in enumerate(rows, start=2):
        cells = []
        for i, (k, _, _) in enumerate(COLS):
            cells.append(cell(col_letter(i) + str(n), r.get(k, ""), status_style.get(r.get("status"), 0) if k == "status" else 0))
        xml_rows.append('<row r="%d">%s</row>' % (n, "".join(cells)))
    last = col_letter(len(COLS) - 1) + str(len(rows) + 1)
    status_col = col_letter([k for k, _, _ in COLS].index("status"))
    sheet = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
             '<sheetViews><sheetView workbookViewId="0" rightToLeft="1"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>'
             '<cols>' + "".join('<col min="%d" max="%d" width="%d" customWidth="1"/>' % (i + 1, i + 1, w) for i, (_, _, w) in enumerate(COLS)) + '</cols>'
             '<sheetData>' + "".join(xml_rows) + '</sheetData>'
             '<autoFilter ref="A1:%s"/>' % last +
             '<dataValidations count="1"><dataValidation type="list" allowBlank="1" sqref="%s2:%s200"><formula1>"%s"</formula1></dataValidation></dataValidations>'
             % (status_col, status_col, ",".join(STATUS)) +
             '</worksheet>')
    fills = '<fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>' + \
            '<fill><patternFill patternType="solid"><fgColor rgb="FF00472B"/></patternFill></fill>' + \
            "".join('<fill><patternFill patternType="solid"><fgColor rgb="%s"/></patternFill></fill>' % FILL[s] for s in STATUS)
    xfs = '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" applyAlignment="1"><alignment wrapText="1" vertical="top"/></xf>' + \
          '<xf numFmtId="0" fontId="1" fillId="2" borderId="0" applyFont="1" applyFill="1" applyAlignment="1"><alignment wrapText="1" vertical="center"/></xf>' + \
          "".join('<xf numFmtId="0" fontId="2" fillId="%d" borderId="0" applyFont="1" applyFill="1" applyAlignment="1"><alignment vertical="top"/></xf>' % (3 + i) for i in range(len(STATUS)))
    # fonts: 0 normal, 1 white bold (header on dark fill), 2 black bold (status cells)
    styles = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
              '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
              '<fonts count="3"><font><sz val="11"/><name val="Arial"/></font>'
              '<font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Arial"/></font>'
              '<font><b/><sz val="11"/><name val="Arial"/></font></fonts>'
              '<fills count="%d">%s</fills>' % (3 + len(STATUS), fills) +
              '<borders count="1"><border/></borders>'
              '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
              '<cellXfs count="%d">%s</cellXfs></styleSheet>' % (2 + len(STATUS), xfs))
    files = {
        "[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>',
        "_rels/.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        "xl/workbook.xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="المتابعة" sheetId="1" r:id="rId1"/></sheets><definedNames><definedName name="_xlnm._FilterDatabase" localSheetId="0" hidden="1">\'المتابعة\'!$A$1:$%s$%d</definedName></definedNames></workbook>' % (col_letter(len(COLS) - 1), len(rows) + 1),
        "xl/_rels/workbook.xml.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>',
        "xl/worksheets/sheet1.xml": sheet,
        "xl/styles.xml": styles,
    }
    folder = os.path.dirname(os.path.abspath(sys.argv[2]))
    os.makedirs(folder, exist_ok=True)
    with zipfile.ZipFile(sys.argv[2], "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(name, data)
    counts = {s: sum(1 for r in rows if r.get("status") == s) for s in STATUS}
    print("tracker written: %s" % sys.argv[2])
    print(" · ".join("%s %d" % (s, n) for s, n in counts.items() if n))
    if unknown:
        print("تنبيه: حالات مش من القائمة، انكتبت بدون لون: %s" % "، ".join(sorted(set(map(str, unknown)))))


if __name__ == "__main__":
    main()
