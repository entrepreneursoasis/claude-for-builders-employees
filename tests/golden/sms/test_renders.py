"""eo-sms renders: every PNG is 1080x1350 and newer than its HTML (a stale PNG once passed a colour check),
the carousel PDF has one page per slide PNG, and render.py without a browser prints the manual line and exits 0.
Usage: python3 tests/golden/sms/test_renders.py   (re-render first: render.py <html> [--slides N])
"""
import sys, os, glob, re, struct, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
RENDER = os.path.join(HERE, "..", "..", "..", "plugins", "eo-sms", "skills", "2-sms-infographic", "scripts", "render.py")
fails = 0


def check(name, ok, detail=""):
    global fails
    fails += not ok
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  " + detail))


def size(p):
    h = open(p, "rb").read(24)
    return struct.unpack(">II", h[16:24]) if h[:8] == b"\x89PNG\r\n\x1a\n" else None


for html in sorted(glob.glob(os.path.join(OUT, "*.html"))):
    stem = html[:-5]
    pngs = sorted(glob.glob(stem + "-[0-9][0-9].png")) or ([stem + ".png"] if os.path.isfile(stem + ".png") else [])
    name = os.path.basename(stem)
    check("%s has PNGs" % name, bool(pngs))
    for p in pngs:
        check("%s is 1080x1350" % os.path.basename(p), size(p) == (1080, 1350), str(size(p)))
        check("%s is newer than its HTML" % os.path.basename(p), os.path.getmtime(p) >= os.path.getmtime(html), "re-render")
    slides = len(re.findall(r'<section class="slide', open(html, encoding="utf-8").read()))
    if slides:
        check("%s has 7 to 9 slides" % name, 7 <= slides <= 9, str(slides))
        check("%s one PNG per slide" % name, len(pngs) == slides, "%d PNG, %d slides" % (len(pngs), slides))
        pdf = stem + ".pdf"
        pages = len(re.findall(rb"/Type\s*/Page[^s]", open(pdf, "rb").read())) if os.path.isfile(pdf) else 0
        check("%s PDF has one page per slide" % name, pages == slides, "%d pages" % pages)
    check("%s is RTL Arabic" % name, 'dir="rtl"' in open(html, encoding="utf-8").read())

any_html = glob.glob(os.path.join(OUT, "*.html"))[0]
p = subprocess.run([sys.executable, "-B", RENDER, any_html], capture_output=True, text=True, env=dict(os.environ, RENDER_NO_BROWSER="1"))
check("no browser: manual export line, exit 0", p.returncode == 0 and "Print" in p.stdout, p.stdout + p.stderr)
p = subprocess.run([sys.executable, "-B", RENDER, os.path.join(OUT, "nope.html")], capture_output=True, text=True)
check("missing HTML stops cleanly", p.returncode == 2 and "Traceback" not in p.stdout + p.stderr)
import shutil, tempfile
odd = tempfile.mkdtemp(prefix="مشروع #2 ")
src = os.path.join(OUT, "itqan-infographic-2026-10-25.html")
shutil.copy(src, odd)
p = subprocess.run([sys.executable, "-B", RENDER, os.path.join(odd, os.path.basename(src))], capture_output=True, text=True)
check("folder with # and Arabic renders", p.returncode == 0 and "OK" in p.stdout and size(os.path.join(odd, "itqan-infographic-2026-10-25.png")) == (1080, 1350), p.stdout + p.stderr)
print("\n%d failures" % fails)
sys.exit(1 if fails else 0)
