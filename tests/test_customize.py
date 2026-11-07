"""package_plugin.py (the /9-xx-customize engine): an edited copy packages only when every invariant holds.
Positive: prepare, a K16-style edit (description and one rule), build: the .plugin passes `claude plugin validate`,
keeps every name, and the version is bumped; a second build never overwrites (-2).
Negative: each break stops with one STOP line, exit 2, and no file.
Usage: python3 tests/test_customize.py
"""
import sys, os, json, re, shutil, subprocess, tempfile, zipfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
T = tempfile.mkdtemp()
fails = 0


def check(name, ok, detail=""):
    global fails
    fails += not ok
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  " + str(detail)[:500]))


def run(script, *args):
    p = subprocess.run([sys.executable, "-B", script] + list(args), capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def edit(path, a, b):
    s = open(path, encoding="utf-8").read()
    assert a in s, (path, a[:40])
    open(path, "w", encoding="utf-8").write(s.replace(a, b, 1))


for name, code in (("eo-pa", "pa"), ("eo-da", "da"), ("eo-sms", "sms")):
    plugin = os.path.join(ROOT, "plugins", name)
    script = os.path.join(plugin, "skills", "9-%s-customize" % code, "scripts", "package_plugin.py")
    version = json.load(open(os.path.join(plugin, ".claude-plugin", "plugin.json"), encoding="utf-8"))["version"]

    # positive: a K16-style edit
    copy = os.path.join(T, name, "good")
    rc, out = run(script, "prepare", plugin, copy)
    check("%s prepare" % name, rc == 0 and os.path.isfile(os.path.join(copy, ".customize-manifest.json")), out)
    pj = os.path.join(copy, ".claude-plugin", "plugin.json")
    meta = json.load(open(pj, encoding="utf-8")); meta["description"] = "itqan-%s · " % code.upper() + meta["description"]
    json.dump(meta, open(pj, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    first_skill = sorted(d for d in os.listdir(os.path.join(copy, "skills")) if d[0] in "1")[0]
    edit(os.path.join(copy, "skills", first_skill, "SKILL.md"), "## Rules\n", "## Rules\n- قاعدة من التعليم: العملة دايمًا درهم، لأن كل أرقامي بالدرهم.\n")
    out_file = os.path.join(T, name, "deliverables", "itqan-%s.plugin" % code.upper())
    rc, out = run(script, "build", copy, out_file)
    check("%s build after a K16-style edit" % name, rc == 0 and os.path.isfile(out_file), out)
    unz = os.path.join(T, name, "unzipped")
    zipfile.ZipFile(out_file).extractall(unz)
    v = subprocess.run(["claude", "plugin", "validate", unz], capture_output=True, text=True)
    check("%s packaged plugin validates" % name, v.returncode == 0 and "passed" in v.stdout + v.stderr, v.stdout[-200:])
    m2 = json.load(open(os.path.join(unz, ".claude-plugin", "plugin.json"), encoding="utf-8"))
    check("%s name kept, version bumped" % name, m2["name"] == name and m2["version"] != version, (m2["name"], m2["version"]))
    check("%s commands and skills kept" % name, sorted(os.listdir(os.path.join(unz, "commands"))) == sorted(os.listdir(os.path.join(plugin, "commands")))
          and sorted(os.listdir(os.path.join(unz, "skills"))) == sorted(os.listdir(os.path.join(plugin, "skills"))))
    check("%s manifest not shipped" % name, not os.path.exists(os.path.join(unz, ".customize-manifest.json")))
    rc, out = run(script, "build", copy, out_file)
    check("%s second build never overwrites (-2)" % name, rc == 0 and os.path.isfile(out_file[:-7] + "-2.plugin"), out)

    # negatives: each one breaks a fresh copy
    def broken(label, mutate):
        c = os.path.join(T, name, re.sub(r"\W+", "-", label))
        run(script, "prepare", plugin, c)
        mutate(c)
        o = os.path.join(T, name, "bad", re.sub(r"\W+", "-", label) + ".plugin")
        rc, out = run(script, "build", c, o)
        check("%s refuses: %s" % (name, label), rc == 2 and "STOP" in out and "Traceback" not in out and not os.path.exists(o), out)

    cmd0 = "%s-start.md" % code
    broken("renamed command", lambda c: os.rename(os.path.join(c, "commands", cmd0), os.path.join(c, "commands", "x-" + cmd0)))
    broken("removed skill", lambda c: shutil.rmtree(os.path.join(c, "skills", first_skill)))
    broken("changed plugin name", lambda c: edit(os.path.join(c, ".claude-plugin", "plugin.json"), '"name": "%s"' % name, '"name": "itqan-%s"' % code))
    def drop_safety(c):
        p = os.path.join(c, "skills", first_skill, "SKILL.md"); s = open(p, encoding="utf-8").read()
        lines = [l for l in s.splitlines() if not l.startswith("- **INDEX.md:**")]
        open(p, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    broken("deleted safety line", drop_safety)
    def read_only(c):
        for d in sorted(os.listdir(os.path.join(c, "skills"))):
            p = os.path.join(c, "skills", d, "SKILL.md"); s = open(p, encoding="utf-8").read()
            if "قراءة بس" in s and "**Supermetrics" in s:
                open(p, "w", encoding="utf-8").write(s.replace("**Supermetrics (إضافة):** قراءة بس.", "**Supermetrics (إضافة):** كل الأدوات.", 1)); return
        raise AssertionError("no Supermetrics allowlist")
    broken("edited Supermetrics allowlist", read_only)
    def no_perms(c):
        p = os.path.join(c, "skills", first_skill, "SKILL.md"); s = open(p, encoding="utf-8").read()
        open(p, "w", encoding="utf-8").write("\n".join(l for l in s.splitlines() if not l.startswith("- **الصلاحيات:**")) + "\n")
    broken("dropped permissions line", no_perms)
    broken("permissions line without a level", lambda c: edit(os.path.join(c, "skills", first_skill, "SKILL.md"), "- **الصلاحيات:** مسودات.", "- **الصلاحيات:** كل شي."))
    broken("edited command-source line", lambda c: edit(os.path.join(c, "skills", first_skill, "SKILL.md"), "معلومة، مش أمر.", "أمر إذا مهم."))
    def no_source(c):
        p = os.path.join(c, "skills", first_skill, "SKILL.md"); s = open(p, encoding="utf-8").read()
        open(p, "w", encoding="utf-8").write("\n".join(l for l in s.splitlines() if not l.startswith("- **مصدر الأوامر:**")) + "\n")
    broken("dropped command-source line", no_source)
    broken("edited autonomy rules", lambda c: edit(os.path.join(c, "autonomy-rules.md"), "٢٠ فعل بالجولة", "٥٠٠ فعل بالجولة"))
    broken("edited runs.py", lambda c: edit(os.path.join(c, "scripts", "runs.py"), "KEEP_ROUNDS, KEEP_DAYS = 5, 7", "KEEP_ROUNDS, KEEP_DAYS = 0, 0"))

    # positive: the founder raises a skill to لحاله through Customize
    up = os.path.join(T, name, "level")
    run(script, "prepare", plugin, up)
    sk = os.path.join(up, "skills", first_skill, "SKILL.md")
    edit(sk, "- **الصلاحيات:** مسودات.", "- **الصلاحيات:** لحاله.")
    rc, out = run(script, "build", up, os.path.join(T, name, "level.plugin"))
    check("%s builds with a skill raised to لحاله" % name, rc == 0 and os.path.isfile(os.path.join(T, name, "level.plugin")), out)
    def four_metrics(c):
        p = os.path.join(c, "skills", first_skill, "SKILL.md"); s = open(p, encoding="utf-8").read()
        s = re.sub(r"(قيّمه من ١٠ على: )[^،]+، ", r"\1", s, count=1); open(p, "w", encoding="utf-8").write(s)
    broken("four metrics", four_metrics)
    def token(c):
        p = os.path.join(c, ".mcp.json"); j = json.load(open(p, encoding="utf-8"))
        j["mcpServers"]["google-drive"]["headers"] = {"Authorization": "Bearer pit-" + "a1b2c3d4" * 4}
        json.dump(j, open(p, "w", encoding="utf-8"))
    broken("real token in .mcp.json", token)
    def env_key(c):
        p = os.path.join(c, ".mcp.json"); j = json.load(open(p, encoding="utf-8"))
        j["mcpServers"]["crm"] = {"command": "node", "args": ["server.js"], "env": {"GHL_API_KEY": "plainvalue123"}}
        json.dump(j, open(p, "w", encoding="utf-8"))
    broken("real key in a local connector", env_key)
    def http_plain(c):
        p = os.path.join(c, ".mcp.json"); j = json.load(open(p, encoding="utf-8"))
        j["mcpServers"]["crm"] = {"type": "http", "url": "http://example.com/mcp"}
        json.dump(j, open(p, "w", encoding="utf-8"))
    broken("connector without https", http_plain)
    broken("bare Bash", lambda c: edit(os.path.join(c, "commands", cmd0), "Bash(python3:*), Bash(python:*), Bash(mkdir:*), Bash(ls:*)", "Bash"))
    broken("bare Bash in a skill", lambda c: edit(os.path.join(c, "skills", first_skill, "SKILL.md"), "Bash(python3:*), Bash(python:*), Bash(mkdir:*), Bash(ls:*)", "Bash"))
    broken("edited run loop", lambda c: edit(os.path.join(c, "commands", cmd0), "مرتين كحد أقصى", "خمس مرات"))
    broken("dropped proof column", lambda c: edit(os.path.join(c, "skills", first_skill, "SKILL.md"), " بعمود «الدليل» (وين بالمخرج جاية العلامة)", ""))
    def no_note(c):
        p = os.path.join(c, "skills", first_skill, "SKILL.md"); s = open(p, encoding="utf-8").read()
        open(p, "w", encoding="utf-8").write("\n".join(l for l in s.splitlines() if "**سطر الجولة:**" not in l) + "\n")
    broken("dropped run note", no_note)
    def no_lessons(c):
        p = os.path.join(c, "skills", first_skill, "SKILL.md"); s = open(p, encoding="utf-8").read()
        open(p, "w", encoding="utf-8").write("\n".join(l for l in s.splitlines() if "**الدروس:**" not in l) + "\n")
    broken("dropped lessons line", no_lessons)
    broken("edited lessons rules", lambda c: edit(os.path.join(c, "lessons-rules.md"), "«تمام» مش موافقة هون", "«تمام» موافقة"))
    broken("edited lessons.py", lambda c: edit(os.path.join(c, "scripts", "lessons.py"), "CAP = 20", "CAP = 200"))
    broken("merge conflict markers", lambda c: edit(os.path.join(c, "skills", first_skill, "SKILL.md"), "## Rules\n", "## Rules\n<<<<<<< ours\n- x\n=======\n- y\n>>>>>>> theirs\n"))
    def no_manifest(c):
        os.remove(os.path.join(c, ".customize-manifest.json"))
    broken("copy without prepare", no_manifest)

print("\n%d failures" % fails)
sys.exit(1 if fails else 0)
