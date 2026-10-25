"""Take a 1280px-wide picture of a dashboard HTML so you can check it by eye before handing it over.

Usage: python3 snapshot.py <dashboard.html> <out.png>
Standard library only. Uses a Chrome, Chromium, Edge or Brave already on the machine, in headless mode.
Opens only the local HTML file. No browser found: one line saying how to check by hand, exit 0.
The phone check stays a human one: open the file on a phone (a headless window is not a phone screen).
"""
import sys, os, glob, shutil, subprocess, tempfile
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
FONT_CSS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "cairo.css")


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


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    html, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    if not os.path.isfile(html):
        print("STOP: ما لقيت الملف: %s" % html)
        sys.exit(2)
    browser = find_browser()
    if not browser:
        print("ما في متصفح headless هون. افتح %s بالمتصفح وجرّب فلتر وحد، وافتحه على جوالك." % os.path.basename(html))
        sys.exit(0)
    if os.path.isfile(out):
        os.remove(out)  # our own previous picture: a failed run must never leave an old one behind
    page = open(html, encoding="utf-8").read()
    if os.path.isfile(FONT_CSS):
        page = page.replace("<head>", "<head>\n<style>%s</style>" % open(FONT_CSS, encoding="utf-8").read(), 1)
    shot = os.path.join(tempfile.mkdtemp(), os.path.basename(html))
    open(shot, "w", encoding="utf-8").write(page)
    print("ثواني وبتطلع الصورة...")
    profile = tempfile.mkdtemp()
    try:
        rc = subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                             "--user-data-dir=" + profile, "--virtual-time-budget=4000", "--window-size=1280,2400",
                             "--screenshot=" + out, Path(shot).as_uri()], capture_output=True, timeout=120).returncode
    except subprocess.TimeoutExpired:
        rc = -1
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    ok = rc == 0 and os.path.isfile(out)
    print(("OK   %s" if ok else "BAD  %s: افتح الملف بالمتصفح وشوفه بإيدك") % os.path.basename(out))


if __name__ == "__main__":
    main()
