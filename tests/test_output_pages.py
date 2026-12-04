"""Output pages and hardcoded connectors: report_page.py escapes everything, connect_tool.py keeps keys off the plugin.

Usage: python3 tests/test_output_pages.py
"""
import json, os, re, shutil, stat, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PLUGINS = [("eo-pa", "pa"), ("eo-da", "da"), ("eo-sms", "sms")]
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else "  " + str(detail)))
    fails += not ok


def read(*p):
    return open(os.path.join(ROOT, *p), encoding="utf-8").read()


tmp = tempfile.mkdtemp()
page = os.path.join(ROOT, "plugins", "eo-pa", "scripts", "report_page.py")
d = os.path.join(tmp, "deliverables")
os.makedirs(d)
md = os.path.join(d, "x.md")
open(md, "w", encoding="utf-8").write("# ملخص · شركة\nسطر\n\n**قرار اليوم:** وافق <img src=x onerror=alert(1)>\n\n## تعارضات\n| أ | ب |\n|---|---|\n| <script>alert(2)</script> | خطر |\n\n## العلامة\n| م | من ١٠ |\n|---|---|\n| دقة | 9 |\n")
r = subprocess.run([sys.executable, page, md, "--primary", "#123456"], capture_output=True, text=True)
out = open(os.path.join(d, "x.html"), encoding="utf-8").read() if os.path.isfile(os.path.join(d, "x.html")) else ""
check("page builds", r.returncode == 0, r.stdout + r.stderr)
body = out[out.index("<body"):]
check("email html is escaped", "<script>alert(2)" not in body and "<img src=x" not in body and "&lt;script&gt;" in body)
check("page loads nothing from outside", "default-src 'none'" in out and not re.search(r"(src|href)=[\"']?https?:|url\(['\"]?https?:|@import", out))
check("page has the dark toggle", 'id="mode"' in out and 'data-theme="dark"' in out)
check("primary colour applied", "#123456" in out)
check("score sits in a closed card at the end", "<details" in out and out.index("<details") > out.index("تعارضات"))
outside = os.path.join(tmp, "x.md")
shutil.copy(md, outside)
r = subprocess.run([sys.executable, page, outside], capture_output=True, text=True)
check("page writes inside deliverables only", r.returncode == 2 and not os.path.exists(os.path.join(tmp, "x.html")))
bad = subprocess.run([sys.executable, page, md, "--primary", "red;}body{display:none"], capture_output=True, text=True)
check("a bad colour is ignored", "red;}body" not in open(os.path.join(d, "x.html"), encoding="utf-8").read())

tokens = {re.search(r"/\* ksa:start \*/.*?/\* ksa:end \*/", read(*p), re.S).group(0) for p in
          [("plugins", n, "scripts", "report_page.py") for n, _ in PLUGINS] + [("plugins", "eo-da", "skills", "3-da-dashboard", "references", "template.html")]}
check("theme tokens identical on pages and dashboard", len(tokens) == 1, len(tokens))
for name, _ in PLUGINS:
    check("%s page script identical" % name, read("plugins", name, "scripts", "report_page.py") == read("plugins", "eo-pa", "scripts", "report_page.py"))
    check("%s has the font" % name, os.path.isfile(os.path.join(ROOT, "plugins", name, "assets", "cairo.css")))
for p in ("eo-pa/skills/1-pa-triage", "eo-pa/skills/2-pa-ceo-brief", "eo-pa/skills/3-pa-weekly", "eo-pa/skills/4-pa-meeting-prep", "eo-da/skills/1-da-check", "eo-da/skills/2-da-analyze", "eo-da/skills/4-da-brief", "eo-sms/skills/1-sms-write", "eo-sms/skills/4-sms-plan"):
    check("%s runs the page" % p, "**الصفحة:**" in read("plugins", *p.split("/"), "SKILL.md"))

# connect_tool: fake Desktop config, fake home
home = os.path.join(tmp, "home")
os.makedirs(home)
cfg = os.path.join(tmp, "cfg.json")
KEY, ARG = "pit-" + "a1b2c3d4" * 4, "sbp_" + "f" * 30
json.dump({"mcpServers": {"crm": {"command": "node", "args": ["/x y/server.js"], "env": {"GHL_API_KEY": KEY, "GHL_LOCATION_ID": "loc1"}},
                          "db": {"command": "/bin/db-mcp", "args": ["--access-token", ARG]},
                          "plain": {"command": "node", "args": ["a.js"]}}}, open(cfg, "w"))
for name, code in PLUGINS:
    work = os.path.join(tmp, "w-" + code)
    os.makedirs(work)
    tool = os.path.join(work, "connect_tool.py")
    shutil.copy(os.path.join(ROOT, "plugins", name, "skills", "9-%s-customize" % code, "scripts", "connect_tool.py"), tool)
    env = dict(os.environ, HOME=home, CLAUDE_DESKTOP_CONFIG=cfg)
    listing = subprocess.run([sys.executable, tool], capture_output=True, text=True, env=env).stdout
    check("%s list shows names, no values" % name, "crm" in listing and KEY not in listing and ARG not in listing)
    for server in ("crm", "db", "plain"):
        r = subprocess.run([sys.executable, tool, server], capture_output=True, text=True, env=env)
        text = open(os.path.join(work, "connector-%s.json" % server), encoding="utf-8").read()
        check("%s %s entry has no secret" % (name, server), KEY not in text and ARG not in text and KEY not in r.stdout and ARG not in r.stdout, r.stdout)
    env_file = os.path.join(home, ".claude-connectors", "crm.env")
    check("%s key kept on the machine, owner only" % name, KEY in open(env_file).read() and stat.S_IMODE(os.stat(env_file).st_mode) == 0o600)
    entry = json.load(open(os.path.join(work, "connector-crm.json")))["entry"]
    probe = subprocess.run(["/bin/sh", "-c", entry["args"][1].replace("exec 'node' '/x y/server.js'", 'printf %s "$GHL_LOCATION_ID"').replace("exec node '/x y/server.js'", 'printf %s "$GHL_LOCATION_ID"')],
                           capture_output=True, text=True, env=dict(os.environ, HOME=home))
    check("%s the launcher loads the key file" % name, probe.stdout == "loc1", probe.stdout + probe.stderr)
    # the built entry passes the packager
    sys.path.insert(0, os.path.join(ROOT, "plugins", name, "skills", "9-%s-customize" % code, "scripts"))
    copy = os.path.join(tmp, "copy-" + code)
    pk = os.path.join(ROOT, "plugins", name, "skills", "9-%s-customize" % code, "scripts", "package_plugin.py")
    subprocess.run([sys.executable, pk, "prepare", os.path.join(ROOT, "plugins", name), copy], capture_output=True, text=True)
    mp = os.path.join(copy, ".mcp.json")
    j = json.load(open(mp, encoding="utf-8"))
    j["mcpServers"]["salesmfast"] = entry
    j["mcpServers"]["crm-online"] = {"type": "http", "url": "https://services.leadconnectorhq.com/mcp/"}
    json.dump(j, open(mp, "w", encoding="utf-8"))
    r = subprocess.run([sys.executable, pk, "build", copy, os.path.join(tmp, code + ".plugin")], capture_output=True, text=True)
    check("%s customize accepts a local and an online connector" % name, r.returncode == 0, r.stdout)
for name, _ in PLUGINS:
    check("%s shelf still has no SalesMfast" % name, "salesmfast" not in read("plugins", name, ".mcp.json").lower())
shutil.rmtree(tmp, ignore_errors=True)
print("\n%d failures" % fails)
sys.exit(1 if fails else 0)
