"""Turn a 1080x1350 HTML (infographic or carousel) into PNG, and the carousel into one PDF for LinkedIn.

Usage:
  python3 render.py <file.html>                 one PNG next to the HTML
  python3 render.py <file.html> --slides 8      one PNG per slide (file-01.png ...) and file.pdf
  add --theme dark                              the dark version, written as file-dark...
Standard library only. Uses a Chrome, Chromium, Edge or Brave already on the machine, in headless mode.
Opens only the local HTML file. No browser found: one line on how to export by hand, exit 0.
"""
import sys, os, glob, shutil, struct, subprocess, tempfile, platform
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
W, H = 1080, 1350
MANUAL = "افتح %s بالمتصفح، وبعدين Print، Save as PDF (أو خذ لقطة شاشة للصورة)."
FONT_CSS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "cairo.css")


def with_embedded_font(html, dark=False):
    """A temporary copy of the page with Cairo embedded, so the picture never depends on the internet or system fonts."""
    page = open(html, encoding="utf-8").read()
    if os.path.isfile(FONT_CSS):
        css = open(FONT_CSS, encoding="utf-8").read()
        page = page.replace("<head>", "<head>\n<style>%s</style>" % css, 1)
    if dark:
        page = page.replace('data-theme="light"', 'data-theme="dark"', 1)
    tmp = os.path.join(tempfile.mkdtemp(), os.path.basename(html))
    open(tmp, "w", encoding="utf-8").write(page)
    return tmp


def find_browser():
    if os.environ.get("RENDER_NO_BROWSER"):  # for testing the fallback line
        return None
    home = os.path.expanduser("~")
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Google", "Chrome", "Application", "chrome.exe"),
    ]
    candidates += sorted(glob.glob(os.path.join(home, "Library/Caches/ms-playwright/chromium-*/chrome-mac*/*.app/Contents/MacOS/*")), reverse=True)
    candidates += sorted(glob.glob(os.path.join(home, ".cache/ms-playwright/chromium-*/chrome-linux*/chrome")), reverse=True)
    for c in candidates:
        if os.path.isfile(c) and os.access(c, os.X_OK):
            return c
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "chrome"):
        p = shutil.which(name)
        if p:
            return p
    return None


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


def chrome(browser, args):
    profile = tempfile.mkdtemp()
    base = [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
            "--no-default-browser-check", "--user-data-dir=" + profile, "--virtual-time-budget=4000"]
    if platform.system() == "Linux":  # a sandboxed session: Chrome hangs here without these
        base += ["--no-sandbox", "--disable-dev-shm-usage"]
    try:
        return subprocess.run(base + args, capture_output=True, text=True, timeout=45).returncode
    except subprocess.TimeoutExpired:
        return -1
    finally:
        shutil.rmtree(profile, ignore_errors=True)


def main():
    if len(sys.argv) < 2 or not sys.argv[1].lower().endswith((".html", ".htm")):
        print(__doc__)
        sys.exit(1)
    html = os.path.abspath(sys.argv[1])
    if not os.path.isfile(html):
        print("STOP: ما لقيت الملف: %s" % html)
        sys.exit(2)
    slides = 0
    if "--slides" in sys.argv:
        try:
            slides = int(sys.argv[sys.argv.index("--slides") + 1])
        except (IndexError, ValueError):
            print("STOP: اكتب عدد الشرائح بعد --slides، مثال: --slides 8")
            sys.exit(2)
    browser = find_browser()
    if not browser:
        print("ما في متصفح headless هون. " + MANUAL % os.path.basename(html))
        sys.exit(0)
    print("ثواني وبتطلع الصور...")
    dark = "--theme" in sys.argv and sys.argv[sys.argv.index("--theme") + 1:][:1] == ["dark"]
    url = Path(with_embedded_font(html, dark)).as_uri()  # percent-encodes spaces, # and Arabic folder names
    stem = html[: html.rfind(".")] + ("-dark" if dark else "")
    outs = []
    targets = [(url + "#slide-%d" % i, "%s-%02d.png" % (stem, i)) for i in range(1, slides + 1)] if slides else [(url, stem + ".png")]
    bad = 0
    for u, out in targets:
        if os.path.isfile(out):
            os.remove(out)  # our own previous render: a failed run must never leave an old PNG that looks fine
        rc = chrome(browser, ["--window-size=%d,%d" % (W, H), "--screenshot=" + out, u])
        size = png_size(out) if os.path.isfile(out) else None
        ok = rc == 0 and size == (W, H)
        bad += not ok
        outs.append(out)
        print("%s  %s  %s" % ("OK " if ok else "BAD", os.path.basename(out), "%dx%d" % size if size else "not written"))
        if rc == -1:  # the browser hung: the next slide would hang too, so stop waiting
            print("المتصفح علّق. " + MANUAL % os.path.basename(html))
            sys.exit(0)
    if slides:
        pdf = stem + ".pdf"
        if os.path.isfile(pdf):
            os.remove(pdf)
        rc = chrome(browser, ["--no-pdf-header-footer", "--print-to-pdf-no-header", "--print-to-pdf=" + pdf, url])
        ok = rc == 0 and os.path.isfile(pdf)
        bad += not ok
        print("%s  %s" % ("OK " if ok else "BAD", os.path.basename(pdf)))
    if bad:
        print("المتصفح ما زبط هالمرة. " + MANUAL % os.path.basename(html))


if __name__ == "__main__":
    main()
