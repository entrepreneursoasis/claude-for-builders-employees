#!/usr/bin/env python3
"""salesmfast: the employee's read-only SalesMfast connector.

Read only by construction: every request passes an allowlist of method and exact path before a socket opens, and
there is no write path in this file. Nothing here can create, change, delete, send or post.
Contact names come back masked ("Ahmad K."). Emails and phone numbers are never returned.

Transport: MCP over stdio, newline JSON-RPC 2.0. Standard library only, Python 3.9+.
Credentials: the first of these with values: SALESMFAST_ENV_FILE, salesmfast.env in the project folder or the current
folder, ~/.salesmfast/salesmfast.env, then the SALESMFAST_PIT and SALESMFAST_LOCATION_ID environment variables.
A missing or refused key never stops the server: tools still list, and each call returns one line and one action.
Adapted from smo-data-analyst (Apache-2.0, see NOTICE).
"""
from __future__ import annotations

import datetime as dt
import http.client
import json
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

SERVER = "salesmfast"
VERSION = "1.0.0"
PROTOCOL = "2025-06-18"
BASE = "https://services.leadconnectorhq.com"
HOST = "services.leadconnectorhq.com"
API_VERSION = "2021-07-28"
USER_AGENT = "eo-salesmfast-readonly/1.0"
MAX_ROWS = 200
MAX_PAGES = 50  # 5,000 deals at 100 a page: a hard stop, and the reply says so

# (method, exact path): the only requests this file can make
ALLOWLIST = [
    ("GET", re.compile(r"^/locations/[A-Za-z0-9]+\Z")),
    ("GET", re.compile(r"^/opportunities/pipelines\Z")),
    ("GET", re.compile(r"^/opportunities/search\Z")),
    ("GET", re.compile(r"^/users/\Z")),
    ("GET", re.compile(r"^/conversations/search\Z")),
    ("GET", re.compile(r"^/calendars/\Z")),
    ("GET", re.compile(r"^/calendars/events\Z")),
    ("POST", re.compile(r"^/contacts/search\Z")),
]

EMAIL = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")
PHONE = re.compile(r"\+?[\d٠-٩][\d٠-٩\s\-.()/]{6,}[\d٠-٩]")
NOT_CONNECTED = ("SalesMfast مش موصول. عبّي `salesmfast.env` بمجلد الشغل (الرمز و Location ID) واحفظه وجرّب مرة ثانية. "
                 "ما زبط أو مجلدك متزامن؟ حطه بـ `~/.salesmfast/salesmfast.env`.")


class Stop(Exception):
    """One line for the founder. Expected: no key, refused key, blocked network."""


def blocked_reason(method, path):
    for m, rx in ALLOWLIST:
        if m == method and rx.match(path):
            return None
    return "Blocked: this connector is read only."  # no path here: a token pasted on the wrong line would print


def parse_env(path):
    vals = {}
    try:
        with open(path, encoding="utf-8-sig") as f:
            for line in f:
                s = line.strip()
                if s and not s.startswith("#") and "=" in s:
                    k, v = s.split("=", 1)
                    vals[k.strip()] = v.strip().strip("'\"")
    except (OSError, UnicodeDecodeError):
        return {}
    return vals


def candidates():
    named = os.environ.get("SALESMFAST_ENV_FILE") or ""
    out = [named] if named and "${" not in named else []
    project = os.environ.get("CLAUDE_PROJECT_DIR") or ""
    if project and "${" not in project:
        out.append(os.path.join(project, "salesmfast.env"))
    out.append(os.path.join(os.getcwd(), "salesmfast.env"))
    out.append(os.path.join(os.path.expanduser("~"), ".salesmfast", "salesmfast.env"))
    return out


def credentials():
    for p in candidates():
        v = parse_env(p)
        if v.get("SALESMFAST_TOKEN") and v.get("SALESMFAST_LOCATION_ID"):
            return v["SALESMFAST_TOKEN"], v["SALESMFAST_LOCATION_ID"]
    token, loc = os.environ.get("SALESMFAST_PIT"), os.environ.get("SALESMFAST_LOCATION_ID")
    if token and loc and "${" not in token + loc:
        return token, loc
    raise Stop(NOT_CONNECTED)


def ssl_context():
    ctx = ssl.create_default_context()
    if not ctx.get_ca_certs():
        for ca in ("/etc/ssl/cert.pem", "/etc/ssl/certs/ca-certificates.crt"):
            if os.path.isfile(ca):
                ctx.load_verify_locations(ca)
                break
    return ctx


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(req.full_url, code, "redirect refused", headers, fp)


def fetch(method, url, headers, data):
    """One network call. Returns (status, body). Tests replace this function."""
    opener = urllib.request.build_opener(NoRedirect(), urllib.request.HTTPSHandler(context=ssl_context()))
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with opener.open(req, timeout=30) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""


def request(method, path, token, params=None, body=None):
    why = blocked_reason(method, path)
    if why:
        raise Stop(why)
    url = BASE + path
    if params:
        url += "?" + urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
    if urllib.parse.urlparse(url).netloc != HOST:
        raise Stop("Blocked: unexpected host.")
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Authorization": "Bearer " + token, "Version": API_VERSION, "Accept": "application/json", "User-Agent": USER_AGENT}
    if data is not None:
        headers["Content-Type"] = "application/json"
    for attempt in (1, 2, 3):
        try:
            code, raw = fetch(method, url, headers, data)
        except ssl.SSLError:
            raise Stop("ما قدرت أتأكد من شهادة SalesMfast من هالجهاز. جرّب من جهاز ثاني أو حدّث Python.")
        except (urllib.error.URLError, OSError, http.client.HTTPException):
            if attempt == 3:
                raise Stop("ما قدرت أوصل لـ %s من هون. بـ Cowork اسمح بهالعنوان بإعدادات الشبكة، وجرّب مرة ثانية." % HOST)
            time.sleep(attempt)
            continue
        if code == 429 or code >= 500:
            if attempt == 3:
                raise Stop("SalesMfast مشغول هلأ. جرّب بعد دقيقة.")
            time.sleep(2 * attempt)
            continue
        if code == 401:
            raise Stop("الرمز مرفوض. تأكد منه بـ `salesmfast.env`.")
        if code == 403:
            raise Stop("الرمز ناقصه صلاحية قراءة لهالشي. زيدها بـ Private Integrations.")
        if code in (400, 404, 422):
            raise Stop("SalesMfast ما قبل الطلب (%d). تأكد من Location ID بـ `salesmfast.env`." % code)
        if code >= 300:
            raise Stop("SalesMfast رد برمز %d." % code)
        try:
            return json.loads(raw.decode("utf-8") or "{}")
        except (UnicodeDecodeError, ValueError):
            raise Stop("SalesMfast رجّع شي مش مقروء. جرّب بعد دقيقة.")


def one(text):
    return " ".join(str(text or "").split())


def mask_name(name, fallback=""):
    parts = [p for p in PHONE.sub(" ", EMAIL.sub(" ", one(name))).split() if "@" not in p and not any(c.isdigit() for c in p)]
    if not parts:
        tail = str(fallback or "")[-4:]
        return "Contact #%s" % tail if tail else "Contact"
    return parts[0] if len(parts) == 1 else "%s %s." % (parts[0], parts[-1][0])


def scrub(text, names=(), first_names=False):
    """No email, no phone, and a known contact name only in its masked form."""
    t = one(text)
    for n in names:
        n = one(n)
        if n:
            t = re.sub(re.escape(n), mask_name(n), t, flags=re.I)
            if first_names:  # any part of the name, also glued to a prefix such as «لأحمد»
                for part in re.split(r"[\s\-'’.]+", n):
                    if len(part) >= 3:
                        t = re.sub(re.escape(part), "[الاسم]", t, flags=re.I)
    return PHONE.sub("[رقم]", EMAIL.sub("[إيميل]", t))


def location(token, loc):
    d = request("GET", "/locations/" + loc, token)
    return d.get("location", d)


def pipelines(token, loc):
    return request("GET", "/opportunities/pipelines", token, {"locationId": loc}).get("pipelines", []) or []


def deals(token, loc):
    """Every deal, with pipeline and stage names. Returns (rows, capped)."""
    pipes, stages = {}, {}
    for p in pipelines(token, loc):
        pipes[p.get("id")] = one(p.get("name"))
        for i, s in enumerate(p.get("stages") or []):
            stages[s.get("id")] = (one(s.get("name")), i)
    rows, after_id, after, seen = [], None, None, set()
    for _ in range(MAX_PAGES):
        d = request("GET", "/opportunities/search", token, {"location_id": loc, "status": "all", "limit": 100, "startAfterId": after_id, "startAfter": after})
        page = d.get("opportunities") or []
        for o in page:
            c = o.get("contact") or {}
            stage = stages.get(o.get("pipelineStageId"), ("?", 99))
            # a deal's title is free text that often holds a client's name, so it is never returned
            rows.append({"contact": mask_name(c.get("name"), c.get("id")),
                         "pipeline": pipes.get(o.get("pipelineId"), "?"), "stage": stage[0], "order": stage[1],
                         "status": (o.get("status") or "open").lower(), "value": float(o.get("monetaryValue") or 0),
                         "owner": o.get("assignedTo") or "", "created": str(o.get("createdAt") or "")[:10]})
        meta = d.get("meta") or {}
        cursor = (meta.get("startAfterId"), meta.get("startAfter"))
        if len(page) < 100 or not cursor[0] or cursor in seen:
            return rows, False
        seen.add(cursor)
        after_id, after = cursor
    return rows, True


def money(v, cur):
    return ("%s %s" % (cur, format(round(v), ","))) if cur else format(round(v), ",")


def note(capped):
    return ["", "ملاحظة: وقفت عند %d صفقة، فالأرقام مش كاملة." % (MAX_PAGES * 100)] if capped else []


def tool_location(a, token, loc):
    d = location(token, loc)
    return json.dumps({k: d.get(k) for k in ("name", "timezone", "country", "currency") if d.get(k)}, ensure_ascii=False, indent=2)


def tool_pipelines(a, token, loc):
    return json.dumps([{"pipeline": one(p.get("name")), "stages": [one(s.get("name")) for s in p.get("stages") or []]} for p in pipelines(token, loc)], ensure_ascii=False, indent=2)


def tool_pipeline_summary(a, token, loc):
    rows, capped = deals(token, loc)
    cur = location(token, loc).get("currency") or ""
    want = one(a.get("pipeline")).lower()
    if want:
        rows = [r for r in rows if want in r["pipeline"].lower()]
    if not rows:
        return "ما في صفقات."
    by = {}
    for r in rows:
        by.setdefault(r["pipeline"], []).append(r)
    out = []
    for name in sorted(by, key=lambda k: -sum(x["value"] for x in by[k] if x["status"] == "open")):
        ds = by[name]
        op, won, lost = ([x for x in ds if x["status"] == s] for s in ("open", "won", "lost"))
        closed = len(won) + len(lost)
        rate = "%d%% (n=%d)" % (round(len(won) * 100 / closed), closed) if closed else "needs closed deals"
        out.append("- %s: open %d, %s · won %d, %s · lost %d · win rate %s" % (name, len(op), money(sum(x["value"] for x in op), cur), len(won), money(sum(x["value"] for x in won), cur), len(lost), rate))
        if want:
            stages = {}
            for x in op:
                stages.setdefault((x["order"], x["stage"]), []).append(x["value"])
            for (_, stage), vals in sorted(stages.items()):
                out.append("  - %s: %d, %s" % (stage, len(vals), money(sum(vals), cur)))
    return "\n".join(out + note(capped))


def tool_deals(a, token, loc):
    rows, capped = deals(token, loc)
    cur = location(token, loc).get("currency") or ""
    status, want = one(a.get("status")).lower(), one(a.get("pipeline")).lower()
    limit = max(1, min(int(a.get("limit") or 25), MAX_ROWS))
    sel = [r for r in rows if (not status or r["status"] == status) and (not want or want in r["pipeline"].lower())]
    sel.sort(key=lambda r: r["created"], reverse=True)
    head = "%d deals match" % len(sel) + (", showing %d" % limit if len(sel) > limit else "")
    body = ["- %s · %s / %s · %s · %s · %s" % (r["contact"], r["pipeline"], r["stage"], r["status"], money(r["value"], cur), r["created"]) for r in sel[:limit]]
    return "\n".join([head, ""] + body + note(capped)) if body else "ما في صفقات."


def tool_owners(a, token, loc):
    rows, capped = deals(token, loc)
    cur = location(token, loc).get("currency") or ""
    users = {u.get("id"): one(u.get("name") or "%s %s" % (u.get("firstName") or "", u.get("lastName") or "")) for u in request("GET", "/users/", token, {"locationId": loc}).get("users", []) or []}
    by = {}
    for r in rows:
        by.setdefault(users.get(r["owner"]) or "Unassigned", []).append(r)
    out = ["- %s: open %s · won %s · %d deals" % (k, money(sum(x["value"] for x in v if x["status"] == "open"), cur), money(sum(x["value"] for x in v if x["status"] == "won"), cur), len(v)) for k, v in sorted(by.items())]
    return "\n".join(out + note(capped)) if out else "ما في أصحاب صفقات."


def tool_contacts(a, token, loc):
    limit = max(1, min(int(a.get("limit") or 25), MAX_ROWS))
    d = request("POST", "/contacts/search", token, body={"locationId": loc, "pageLimit": limit, "page": 1})
    rows = d.get("contacts") or []
    names = [mask_name(" ".join(x for x in (c.get("firstName"), c.get("lastName")) if x) or c.get("contactName"), c.get("id")) for c in rows]
    return "\n".join(["%s contacts in the account, showing %d masked names. Emails and phones are never returned." % (d.get("total", len(rows)), len(names)), ""] + ["- " + n for n in names])


def tool_conversations(a, token, loc):
    limit = max(1, min(int(a.get("limit") or 25), 100))  # this endpoint refuses more than 100 (verified live)
    d = request("GET", "/conversations/search", token, {"locationId": loc, "limit": limit})
    out = []
    for c in d.get("conversations") or []:
        full = c.get("fullName") or c.get("contactName")
        ms = c.get("lastMessageDate")
        when = dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).strftime("%Y-%m-%d") if isinstance(ms, (int, float)) else ""
        out.append("- %s · %s · unread %s · %s · %s" % (mask_name(full, c.get("contactId")), when, c.get("unreadCount", 0), one(c.get("lastMessageType")), scrub(c.get("lastMessageBody"), [c.get("fullName"), c.get("contactName")], True)[:140]))
    return "\n".join(["%s conversations, showing %d." % (d.get("total", len(out)), len(out)), ""] + out) if out else "ما في محادثات."


def tool_calendar_events(a, token, loc):
    days = max(1, min(int(a.get("days") or 7), 31))
    now = dt.datetime.now(dt.timezone.utc)
    start, end = int(now.timestamp() * 1000), int((now + dt.timedelta(days=days)).timestamp() * 1000)
    out = []
    for c in (request("GET", "/calendars/", token, {"locationId": loc}).get("calendars") or [])[:20]:
        ev = request("GET", "/calendars/events", token, {"locationId": loc, "calendarId": c.get("id"), "startTime": start, "endTime": end})
        for e in ev.get("events") or []:
            # an appointment's title is free text that often holds a client's name, so it is never returned
            out.append("- %s · %s · %s" % (str(e.get("startTime") or "")[:16], one(c.get("name")), one(e.get("appointmentStatus"))))
    return "\n".join(["%d appointments in the next %d days." % (len(out), days), ""] + sorted(out)) if out else "ما في مواعيد بالأيام الجاية (%d)." % days


def schema(**props):
    return {"type": "object", "properties": props, "additionalProperties": False}


LIMIT = {"type": "integer", "minimum": 1, "maximum": MAX_ROWS}
TOOLS = [
    ("salesmfast_location", "The SalesMfast account this folder reads: name, timezone, country, currency. Read only.", schema(), tool_location),
    ("salesmfast_pipelines", "Pipelines and their stages in order. Read only.", schema(), tool_pipelines),
    ("salesmfast_pipeline_summary", "Open, won and lost counts and value per pipeline, with win rate. Name a pipeline to get open deals per stage. Read only.", schema(pipeline={"type": "string"}), tool_pipeline_summary),
    ("salesmfast_deals", "Deals, newest first, with masked contact names. Read only; no emails or phones.", schema(status={"type": "string", "enum": ["open", "won", "lost", "abandoned"]}, pipeline={"type": "string"}, limit=LIMIT), tool_deals),
    ("salesmfast_owners", "Open and won value per deal owner on your team. Read only.", schema(), tool_owners),
    ("salesmfast_contacts", "Count contacts and show masked names. Read only; no emails or phones.", schema(limit=LIMIT), tool_contacts),
    ("salesmfast_conversations", "Recent conversations: masked name, date, unread count, channel and a short scrubbed last message. Read only.", schema(limit=LIMIT), tool_conversations),
    ("salesmfast_calendar_events", "Appointments in the coming days, default 7, most 31. Read only.", schema(days={"type": "integer", "minimum": 1, "maximum": 31}), tool_calendar_events),
]
HANDLERS = {t[0]: t[3] for t in TOOLS}


def call(name, args):
    try:
        token, loc = credentials()
        return HANDLERS[name](args, token, loc), False
    except Stop as e:
        return str(e), True
    except Exception as e:  # a bug here must not take the connector down, and the class name carries no data
        return "%s ما زبط (%s). جرّب مرة ثانية." % (name, e.__class__.__name__), True


def handle(m):
    method, rid = m.get("method"), m.get("id")
    if method == "initialize":
        result = {"protocolVersion": PROTOCOL, "capabilities": {"tools": {}}, "serverInfo": {"name": SERVER, "version": VERSION},
                  "instructions": "Read-only SalesMfast. Contact names are masked; emails and phones are never returned."}
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": [{"name": n, "description": d, "inputSchema": s} for n, d, s, _ in TOOLS]}
    elif method == "tools/call":
        p = m.get("params") or {}
        if p.get("name") not in HANDLERS:
            return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32602, "message": "Unknown tool. This connector is read only."}}
        text, is_error = call(p["name"], p.get("arguments") or {})
        result = {"content": [{"type": "text", "text": text}]}
        if is_error:
            result["isError"] = True
    elif method in ("resources/list", "prompts/list"):
        result = {"resources": [], "prompts": []}
    elif rid is None:
        return None
    else:
        return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "Method not found"}}
    return None if rid is None else {"jsonrpc": "2.0", "id": rid, "result": result}


def main():
    for stream in (sys.stdin, sys.stdout):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    for line in sys.stdin:
        try:
            m = json.loads(line)
        except ValueError:
            continue
        try:
            out = handle(m) if isinstance(m, dict) else None
        except Exception:
            out = {"jsonrpc": "2.0", "id": m.get("id"), "error": {"code": -32603, "message": "Internal error"}}
        if out is not None:
            sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
