"""Hardcode a connector that already works on this computer into your employee, with its keys kept off the plugin.

Usage (in Terminal on your own computer, from the folder that holds this file):
  python3 connect_tool.py            list the local connectors in Claude Desktop, names only
  python3 connect_tool.py <name>     write connector-<name>.json next to this file, for /9-xx-customize

The keys and tokens go to ~/.claude-connectors/<name>.env, readable by you only. The .json holds the command and no
secret, so the .plugin file stays safe to pass around. Values are never printed.
Standard library only. Reads the Claude Desktop config, changes nothing in it.
"""
import sys, os, re, json, shlex, stat

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
SECRET_KEY = re.compile(r"key|token|secret|pass|auth", re.I)
SECRET_FLAG = re.compile(r"^--?[\w-]*(key|token|secret|pass|auth)[\w-]*$", re.I)
SAFE_NAME = re.compile(r"^[A-Za-z0-9._-]+$")


def config_path():
    env = os.environ.get("CLAUDE_DESKTOP_CONFIG")
    if env:
        return env
    if sys.platform == "darwin":
        return os.path.expanduser("~/Library/Application Support/Claude/claude_desktop_config.json")
    if os.name == "nt":
        return os.path.join(os.environ.get("APPDATA", ""), "Claude", "claude_desktop_config.json")
    return os.path.expanduser("~/.config/Claude/claude_desktop_config.json")


def servers():
    path = config_path()
    if not os.path.isfile(path):
        print("STOP: ما لقيت إعدادات Claude Desktop هون. شغّل هالسطر بـ Terminal على جهازك مش بـ Cowork.")
        print("      Claude Desktop config not found here: run this in Terminal on your own computer.")
        sys.exit(3)
    try:
        return json.load(open(path, encoding="utf-8")).get("mcpServers", {})
    except ValueError:
        print("STOP: ملف الإعدادات مش مقروء.")
        sys.exit(2)


def has_secret(cfg):
    args = [str(a) for a in cfg.get("args", [])]
    return any(SECRET_KEY.search(k) for k in (cfg.get("env") or {})) or any(SECRET_FLAG.match(a) for a in args)


def build(name, cfg):
    """(entry for .mcp.json, secrets for the private file). The entry never holds a secret value."""
    env = {str(k): str(v) for k, v in (cfg.get("env") or {}).items()}
    args, secrets, n = [], dict(env), 0
    raw = [str(a) for a in cfg.get("args", [])]
    for i, a in enumerate(raw):
        if i and SECRET_FLAG.match(raw[i - 1]):
            n += 1
            secrets["CONNECTOR_ARG_%d" % n] = a
            args.append('"$CONNECTOR_ARG_%d"' % n)
        else:
            args.append(shlex.quote(a))
    if not secrets:
        return {"command": str(cfg.get("command")), "args": raw}, {}
    line = 'set -a; . "$HOME/.claude-connectors/%s.env"; set +a; exec %s %s' % (name, shlex.quote(str(cfg.get("command"))), " ".join(args))
    return {"command": "/bin/sh", "args": ["-c", line.strip()]}, secrets


def main():
    all_servers = servers()
    if len(sys.argv) < 2:
        print("الموصّلات المحلية على جهازك:")
        for k, v in all_servers.items():
            print("  %s%s" % (k, "  (بمفتاح)" if has_secret(v) else ""))
        return
    name = sys.argv[1]
    if name not in all_servers or not SAFE_NAME.match(name):
        print("STOP: ما لقيت موصّل بهالاسم. شغّل الملف بدون اسم عشان تشوف القائمة.")
        sys.exit(2)
    if os.name == "nt" and has_secret(all_servers[name]):
        print("STOP: موصّل بمفتاح على Windows ما بينضاف هيك: خليه Desktop connector.")
        sys.exit(2)
    entry, secrets = build(name, all_servers[name])
    if secrets:
        folder = os.path.expanduser("~/.claude-connectors")
        os.makedirs(folder, mode=0o700, exist_ok=True)
        path = os.path.join(folder, name + ".env")
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, stat.S_IRUSR | stat.S_IWUSR)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            for k, v in secrets.items():
                if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", k):
                    f.write("%s=%s\n" % (k, shlex.quote(v)))
        os.chmod(path, 0o600)
    out = os.path.join(HERE, "connector-%s.json" % name)
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"name": name, "entry": entry}, f, ensure_ascii=False, indent=2)
    print("OK   connector-%s.json" % name)
    print("     المفاتيح بقيت على جهازك. ارجع لـ Cowork وقول تمام.")


if __name__ == "__main__":
    main()
