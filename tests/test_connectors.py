"""Connectors: every plugin lists at least two directory connectors in .mcp.json, by public https URL only
(no token, header, env var or local command), each documented in CONNECTORS.md, with an English README.md.
SalesMfast and HighLevel's own MCP are never listed: SalesMfast arrives as a Desktop connector. Plus the Arabic README-AR.md. The .plugin files in dist match the plugin zips byte for byte.
Usage: python3 tests/test_connectors.py
"""
import sys, os, json, filecmp, re
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
EXPECTED = {"eo-pa": {"gmail", "google-calendar", "google-drive", "microsoft-365", "supermetrics"},
            "eo-da": {"google-drive", "microsoft-365", "supermetrics"},
            "eo-sms": {"metricool", "google-drive", "microsoft-365", "supermetrics"}}
fails = 0


def check(name, ok, detail=""):
    global fails
    fails += not ok
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  " + str(detail)))


for name, want in EXPECTED.items():
    base = os.path.join(ROOT, "plugins", name)
    raw = open(os.path.join(base, ".mcp.json"), encoding="utf-8").read()
    servers = json.loads(raw).get("mcpServers", {})
    check("%s lists at least two connectors" % name, len(servers) >= 2, len(servers))
    check("%s lists the decided connectors" % name, set(servers) == want, sorted(servers))
    for key, cfg in servers.items():
        check("%s/%s is http with an https URL" % (name, key), cfg.get("type") == "http" and str(cfg.get("url", "")).startswith("https://"), cfg)
        check("%s/%s carries no secret or local command" % (name, key), set(cfg) <= {"type", "url"} and "${" not in json.dumps(cfg), cfg)
    check("%s .mcp.json has no token-like text" % name, not re.search(r"(?i)bearer|token|api[_-]?key|secret|password|pit-", raw))
    check("%s never points at HighLevel" % name, "leadconnectorhq" not in raw.lower() and "salesmfast" not in raw.lower())
    con = open(os.path.join(base, "CONNECTORS.md"), encoding="utf-8").read()
    check("%s CONNECTORS.md documents every server" % name, all("`%s`" % k in con for k in servers), [k for k in servers if "`%s`" % k not in con])
    check("%s has README.md and README-AR.md" % name, os.path.isfile(os.path.join(base, "README.md")) and os.path.isfile(os.path.join(base, "README-AR.md")))
    z, p = os.path.join(ROOT, "dist", name + ".zip"), os.path.join(ROOT, "dist", name + ".plugin")
    if os.path.isfile(z):
        check("%s.plugin matches %s.zip" % (name, name), os.path.isfile(p) and filecmp.cmp(z, p, shallow=False))
print("\n%d failures" % fails)
sys.exit(1 if fails else 0)
