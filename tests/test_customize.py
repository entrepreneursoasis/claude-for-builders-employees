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
        lines = [l for l in s.splitlines() if not re.search(r"ترسل|تنشر|تحذف|مسودات بس|قراءة بس|بينرسل|بينشر|بتنرسل", l)]
        open(p, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    broken("deleted safety line", drop_safety)
    def four_metrics(c):
        p = os.path.join(c, "skills", first_skill, "SKILL.md"); s = open(p, encoding="utf-8").read()
        s = re.sub(r"(قيّمه من ١٠ على: )[^،]+، ", r"\1", s, count=1); open(p, "w", encoding="utf-8").write(s)
    broken("four metrics", four_metrics)
    def token(c):
        p = os.path.join(c, ".mcp.json"); j = json.load(open(p, encoding="utf-8"))
        j["mcpServers"]["google-drive"]["headers"] = {"Authorization": "Bearer pit-" + "a1b2c3d4" * 4}
        json.dump(j, open(p, "w", encoding="utf-8"))
    broken("real token in .mcp.json", token)
    def smf(mutate):
        def go(c):
            p = os.path.join(c, ".mcp.json"); j = json.load(open(p, encoding="utf-8")); mutate(j["mcpServers"]["salesmfast"])
            json.dump(j, open(p, "w", encoding="utf-8"))
        return go
    broken("changed salesmfast command", smf(lambda e: e.update(command="sh")))
    broken("extra env on salesmfast", smf(lambda e: e["env"].update(SALESMFAST_PIT="x")))
    broken("edited read-only server", lambda c: edit(os.path.join(c, "mcp", "salesmfast_readonly.py"), 'MAX_ROWS = 200', 'MAX_ROWS = 2000'))
    def new_mcp(c):
        open(os.path.join(c, "mcp", "json.py"), "w", encoding="utf-8").write("x = 1\n")
    broken("new file in mcp", new_mcp)
    broken("removed read-only server", lambda c: os.remove(os.path.join(c, "mcp", "salesmfast_readonly.py")))
    def highlevel(c):
        p = os.path.join(c, ".mcp.json"); j = json.load(open(p, encoding="utf-8"))
        j["mcpServers"]["crm"] = {"type": "http", "url": "https://services.leadconnectorhq.com/mcp/"}
        json.dump(j, open(p, "w", encoding="utf-8"))
    broken("HighLevel added back", highlevel)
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
    broken("edited learn skill", lambda c: edit(os.path.join(c, "skills", "8-%s-learn" % code, "SKILL.md"), "«تمام» مش موافقة هون", "«تمام» موافقة"))
    broken("edited lessons.py", lambda c: edit(os.path.join(c, "skills", "8-%s-learn" % code, "scripts", "lessons.py"), "CAP = 20", "CAP = 200"))
    broken("edited customize copy of lessons.py", lambda c: edit(os.path.join(c, "skills", "9-%s-customize" % code, "scripts", "lessons.py"), "CAP = 20", "CAP = 200"))
    def extra_learn(c):
        d = os.path.join(c, "skills", "7-%s-learn" % code); os.makedirs(d)
        open(os.path.join(d, "SKILL.md"), "w", encoding="utf-8").write("---\nname: 7-%s-learn\ndescription: x\n---\n" % code)
    broken("added skill ending -learn with no gate", extra_learn)
    def no_manifest(c):
        os.remove(os.path.join(c, ".customize-manifest.json"))
    broken("copy without prepare", no_manifest)

print("\n%d failures" % fails)
sys.exit(1 if fails else 0)
