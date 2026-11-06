"""The read-only SalesMfast server: nothing outside the allowlist reaches the network, nothing personal leaves, and a
missing or refused key never stops it. No network and no account. Usage: python3 tests/test_salesmfast_server.py
"""
import sys, os, re, json, glob, subprocess, tempfile, importlib.util, urllib.error
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PATH = os.path.join(ROOT, "plugins", "eo-pa", "mcp", "salesmfast_readonly.py")
spec = importlib.util.spec_from_file_location("smf", PATH); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
M.time.sleep = lambda s: None
fails = 0
SECRET = "pit-secret-value-123456"


def check(name, ok, detail=""):
    global fails
    fails += not ok
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  " + str(detail)[:300]))


for method, path in (("PUT", "/contacts/abc"), ("POST", "/opportunities/search"), ("DELETE", "/locations/abc"), ("GET", "/contacts/"), ("POST", "/conversations/messages"),
                     ("GET", "/locations/abc/../x"), ("GET", "/users/\n"), ("POST", "/contacts/"), ("PATCH", "/users/"), ("POST", "/social-media-posting/abc/posts")):
    check("refused: %s %r" % (method, path), M.blocked_reason(method, path))
for method, path in (("GET", "/locations/abc123"), ("GET", "/opportunities/search"), ("POST", "/contacts/search"), ("GET", "/calendars/events"), ("GET", "/conversations/search")):
    check("allowed: %s %s" % (method, path), M.blocked_reason(method, path) is None)
src = open(PATH, encoding="utf-8").read()
check("no write verb in the allowlist", not re.search(r'\("(PUT|PATCH|DELETE)"', src) and [m for m, _ in M.ALLOWLIST if m != "GET"] == ["POST"])

called = []
def no_net(*a):
    called.append(a); raise AssertionError("network")
M.fetch = no_net
try:
    M.request("DELETE", "/contacts/abc", "t"); check("blocked request raises", False)
except M.Stop:
    check("blocked before any network call", not called)


def replies(*seq):
    it = iter(seq)
    def fake(method, url, headers, data):
        called.append((method, url, headers))
        x = next(it)
        if isinstance(x, Exception):
            raise x
        return x
    M.fetch = fake


def err(*seq):
    replies(*seq)
    try:
        M.request("GET", "/users/", SECRET, {"locationId": "abc"}); return ""
    except M.Stop as e:
        return str(e)


check("401 names the key", "مرفوض" in err((401, b"")))
check("403 names the scope", "صلاحية" in err((403, b"")))
check("404 names Location ID", "Location ID" in err((404, b"")))
check("a redirect is refused", "رد برمز 302" in err((302, b"")))
check("three 429s stop", "مشغول" in err((429, b""), (429, b""), (429, b"")))
replies((429, b""), (200, b'{"users": []}')); check("a 429 retries", M.request("GET", "/users/", SECRET) == {"users": []})
check("unreachable names the network", "الشبكة" in err(*[urllib.error.URLError("x")] * 3))
check("not JSON stops", "مش مقروء" in err((200, b"<html>")))
for label, m in (("401", err((401, b"")),),):
    check("no token in an error", SECRET not in label + m)

M.fetch = no_net
try:
    M.request("GET", "/locations/" + SECRET + "/x", "t"); check("a bad path stops", False)
except M.Stop as e:
    check("a token on the wrong line never prints", SECRET not in str(e), str(e))
check("a bare address goes from a name", "@" not in M.mask_name("ahmad@gmail Sara", "x"))
s = M.scrub("Dear Mr Khalil, لأحمد 050/123/4567", ["Ahmad Khalil"], True)
check("every part of the name goes, even glued to a prefix", "Khalil" not in s and "أحمد" in M.scrub("لأحمد", ["خالد"], True) and "4567" not in s, s)
s = M.scrub("شكرًا لأحمد", ["أحمد خليل"], True)
check("an Arabic name with a prefix goes", "أحمد" not in s, s)
s = M.scrub("Dear Hassan and Mr Rashid", ["Noor-Hassan", "Al-Rashid"], True)
check("hyphenated names go too", "Hassan" not in s and "Rashid" not in s, s)
cases = {"name": "Ahmad Khalil", "id": "abcd1234"}
check("names are masked", M.mask_name("Ahmad Khalil") == "Ahmad K." and M.mask_name("أحمد خليل") == "أحمد خ.")
check("an email as a name becomes an id", M.mask_name("a@b.co", "xy1234") == "Contact #1234")
check("an email inside a name goes", "@" not in M.mask_name("a@b.co Ahmad", "x") and "1234" not in M.mask_name("Ahmad 0521234567", "x"))
s = M.scrub("Hi Ahmad Khalil, call +971 52 472 3173 or a.b@c.co", ["Ahmad Khalil"])
check("scrub removes name, phone and email", "Khalil" not in s and "3173" not in s and "a.b@c.co" not in s, s)
s = M.scrub("Good day Ahmad, ٠٥٢١٢٣٤٥٦٧", ["Ahmad Khalil"], True)
check("message previews hide first names and Arabic digits", "Ahmad" not in s and "٤٥٦" not in s, s)

PIPES = json.dumps({"pipelines": [{"id": "p1", "name": "Sales", "stages": [{"id": "s1", "name": "New"}, {"id": "s2", "name": "Won"}]}]}).encode()
OPP = {"id": "o1", "name": "Ahmad Khalil - a@b.co", "pipelineId": "p1", "pipelineStageId": "s1", "status": "open", "monetaryValue": 100, "contact": {"name": "Ahmad Khalil", "id": "c1", "email": "a@b.co", "phone": "+971524723173"}}
LOC = json.dumps({"location": {"name": "Acme", "currency": "AED", "email": "owner@acme.co", "phone": "+971500000000"}}).encode()
def route(method, url, headers, data):
    if "/opportunities/pipelines" in url: return 200, PIPES
    if "/opportunities/search" in url: return 200, json.dumps({"opportunities": [OPP], "meta": {}}).encode()
    if "/locations/" in url: return 200, LOC
    if "/contacts/search" in url: return 200, json.dumps({"contacts": [{"id": "c1", "firstName": "Ahmad", "lastName": "Khalil", "email": "a@b.co", "phone": "+971524723173"}], "total": 1}).encode()
    if "/conversations/search" in url: return 200, json.dumps({"conversations": [{"fullName": "Ahmad Khalil", "lastMessageBody": "Hi Ahmad, mail a@b.co", "lastMessageDate": 1790000000000, "lastMessageType": "TYPE_EMAIL", "unreadCount": 1}], "total": 1}).encode()
    if "/users/" in url: return 200, b'{"users": [{"id": "u1", "name": "Sara Team"}]}'
    if "/calendars/events" in url: return 200, b'{"events": [{"title": "Call a@b.co", "startTime": "2026-11-07 10:00", "appointmentStatus": "confirmed"}]}'
    if "/calendars/" in url: return 200, b'{"calendars": [{"id": "k1", "name": "Main"}]}'
    return 404, b""
M.fetch = route
os.environ.update(SALESMFAST_PIT=SECRET, SALESMFAST_LOCATION_ID="abc123")
os.environ.pop("SALESMFAST_ENV_FILE", None); os.environ.pop("CLAUDE_PROJECT_DIR", None)
cwd = os.getcwd(); os.chdir(tempfile.mkdtemp()); M.os.path.expanduser = lambda p: os.getcwd()
for name, _, _, _ in M.TOOLS:
    text, bad = M.call(name, {"limit": 5})
    check("%s answers" % name, not bad, text)
    check("%s leaks no email, phone, full name or token" % name, not re.search(r"@|971|Khalil|" + SECRET, text), text)
OPP["name"] = "Sara Mansour - Consultation"; OPP["contact"] = {}
text, _ = M.call("salesmfast_deals", {})
check("a deal title is never returned", "Sara" not in text and "Mansour" not in text and "Consultation" not in text, text)
OPP["contact"] = {"name": "Ahmad Khalil", "id": "c1"}
EV = route
def titled(method, url, headers, data):
    if "/calendars/events" in url:
        return 200, b'{"events": [{"title": "Ahmad Khalil - Consultation", "startTime": "2026-11-07 10:00", "appointmentStatus": "confirmed"}]}'
    return EV(method, url, headers, data)
M.fetch = titled
text, _ = M.call("salesmfast_calendar_events", {})
check("an appointment title is never returned", "Khalil" not in text and "Consultation" not in text, text)
M.fetch = route
text, _ = M.call("salesmfast_pipeline_summary", {"pipeline": "Sales"})
check("summary gives open deals per stage", "New: 1, AED 100" in text, text)

def pages(method, url, headers, data):
    if "/opportunities/search" in url:
        n = len(called); called.append(1)
        return 200, json.dumps({"opportunities": [dict(OPP, id="o%d" % n)] * 100, "meta": {"startAfterId": "x%d" % n, "startAfter": n}}).encode()
    return route(method, url, headers, data)
M.fetch = pages; M.MAX_PAGES = 2
text, _ = M.call("salesmfast_pipeline_summary", {})
check("a capped result says so", "مش كاملة" in text, text)
M.fetch = route

seen = []
def capture(method, url, headers, data):
    seen.append(url); return route(method, url, headers, data)
M.fetch = capture; M.call("salesmfast_conversations", {"limit": 200}); M.fetch = route
check("conversations never ask for more than the API allows", "limit=100" in seen[0], seen)

import http.client
def broken_read(method, url, headers, data):
    raise http.client.IncompleteRead(b"x")
M.fetch = broken_read
text, bad = M.call("salesmfast_location", {})
check("a dropped connection is an answer, not a crash", bad and "الشبكة" in text, text)
M.fetch = route
text, bad = M.call("salesmfast_deals", {"limit": 10 ** 400})
check("a huge limit is safe", isinstance(text, str), text)
text, bad = M.call("salesmfast_deals", {"limit": float("inf")})
check("an infinite limit is an answer, not a crash", bad and "\n" not in text, text)

d = tempfile.mkdtemp(); f = os.path.join(d, "s.env")
open(f, "w", encoding="utf-8").write("﻿# note\nSALESMFAST_TOKEN=file-token\nSALESMFAST_LOCATION_ID='loc1'\n")
os.environ["SALESMFAST_ENV_FILE"] = f
check("a file beats the environment, BOM and quotes handled", M.credentials() == ("file-token", "loc1"), M.credentials())
os.environ["SALESMFAST_ENV_FILE"] = "${CLAUDE_PROJECT_DIR}/salesmfast.env"
check("an unexpanded path is ignored", M.credentials() == (SECRET, "abc123"), M.candidates())
open("salesmfast.env", "w", encoding="utf-8").write("SALESMFAST_TOKEN=folder\nSALESMFAST_LOCATION_ID=loc2\n")
check("salesmfast.env in the folder works", M.credentials() == ("folder", "loc2"))
os.remove("salesmfast.env"); open("salesmfast.env", "w", encoding="utf-8").write("SALESMFAST_TOKEN=\nSALESMFAST_LOCATION_ID=\n")
os.environ.pop("SALESMFAST_PIT"); os.environ.pop("SALESMFAST_LOCATION_ID")
text, bad = M.call("salesmfast_location", {})
check("an empty file says what to do, in one line", bad and "`salesmfast.env`" in text and "\n" not in text, text)
os.chdir(cwd)

env = {k: v for k, v in os.environ.items() if not k.startswith("SALESMFAST")}
env["HOME"] = tempfile.mkdtemp()
msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "method": "notifications/initialized"}, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "salesmfast_location", "arguments": {}}}, {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "send_message", "arguments": {}}}]
r = subprocess.run([sys.executable, PATH], input="not json\n" + "\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True, encoding="utf-8", cwd=tempfile.mkdtemp(), env=env, timeout=30)
lines = [json.loads(l) for l in r.stdout.splitlines()]
check("stdout is pure JSON-RPC, one reply per request", [x["id"] for x in lines] == [1, 2, 3, 4], r.stdout[:200])
check("eight tools list with no key", len(lines[1]["result"]["tools"]) == 8)
check("every tool says read only or masked", all("Read only" in t["description"] or "read only" in t["description"] for t in lines[1]["result"]["tools"]))
check("no key is an answer, not a crash", lines[2]["result"].get("isError") and "salesmfast.env" in lines[2]["result"]["content"][0]["text"], lines[2])
check("an unknown tool is refused", "error" in lines[3])
check("nothing on stderr", not r.stderr, r.stderr)
skills = glob.glob(os.path.join(ROOT, "plugins", "*", "skills", "*", "SKILL.md")) + glob.glob(os.path.join(ROOT, "plugins", "*", "commands", "*.md"))
check("no skill reads the token file", not [p for p in skills if re.search(r"(اقرأ|Read)[^\n]{0,40}salesmfast\.env", open(p, encoding="utf-8").read())])
print("\n%d failures" % fails)
sys.exit(1 if fails else 0)
