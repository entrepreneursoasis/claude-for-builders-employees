"""skills-extra/5-pa-meeting-followup: a standalone skill a student injects into eo-pa with P7PA and /9-pa-customize.
Static: the frozen lines match 4-pa-meeting-prep, the Check gate has the expert and five metrics, the permissions line
has a level, the description carries the trigger words, no dash, no practice-company facts.
Injection: the real packager (prepare, inject exactly what P7PA asks, build) returns OK, keeps every eo-pa skill, adds
step 5, bumps the version; a skill with a broken gate is refused. The row and line P7PA asks for match what is tested.
Usage: python3 tests/test_extra_skills.py
"""
import os, re, sys, json, shutil, subprocess, tempfile, zipfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PA = os.path.join(ROOT, "plugins", "eo-pa")
EXTRA = os.path.join(ROOT, "skills-extra")
NAME = "5-pa-meeting-followup"
fails = 0


def check(name, ok, detail=""):
    global fails
    fails += not ok
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  " + str(detail)[:300]))


def read(*p):
    return open(os.path.join(*p), encoding="utf-8").read()


new = read(EXTRA, NAME, "SKILL.md")
model = read(PA, "skills", "4-pa-meeting-prep", "SKILL.md")
guide = read(EXTRA, "add-5-pa-meeting-followup-ar.md")


def line(text, mark):
    found = [l for l in text.splitlines() if l.startswith("- " + mark)]
    return found[0] if len(found) == 1 else None


# frozen lines, identical to the model skill (the skill name is the only difference where the line names it)
for mark in ("**سطر الجولة:**", "**الدروس:**", "**مصدر الأوامر:**", "**INDEX.md:**", "**الصفحة:**"):
    a, b = line(new, mark), line(model, mark)
    check("frozen line %s identical to 4-pa-meeting-prep" % mark, a is not None and a == b, a)
a, b = line(new, "**مكان الملفات:**"), line(model, "**مكان الملفات:**")
check("**مكان الملفات:** identical apart from the skill name", a is not None and a == b.replace("4-pa-meeting-prep", NAME), a)
check("works outside the employee too", line(new, "**برا الموظف:**") is not None and "P7" in line(new, "**برا الموظف:**"))

# frontmatter
fm = re.search(r"^---\n(.*?)\n---", new, re.S).group(1)
check("name is the folder name", re.search(r"^name: %s$" % NAME, fm, re.M))
desc = re.search(r'^description: "(.*)"$', fm, re.M)
check("description is one quoted line", bool(desc))
for word in ("تابع الاجتماع", "اكتب المحضر", "شو اتفقنا", "follow-up", "Calendar", "Gmail", "Drive", "مهمة مجدولة", "ما بيرسل"):
    check("description has «%s»" % word, desc and word in desc.group(1))
check("frontmatter tools identical to the model", re.search(r"^allowed-tools: .*$", fm, re.M).group(0) ==
      re.search(r"^allowed-tools: .*$", model, re.M).group(0))
check("no bare Bash", not re.search(r"^allowed-tools:.*\bBash\b(?!\()", fm, re.M))

# sections
heads = re.findall(r"(?m)^## (\w+)$", re.sub(r"```.*?```", "", new, flags=re.S))
check("five sections in order", heads == ["Voice", "Rules", "Steps", "Output", "Check"], heads)

# permissions
perm = [l for l in new.splitlines() if l.startswith("- **الصلاحيات:**")]
check("one permissions line", len(perm) == 1, perm)
check("permissions level is مسودات", perm and perm[0].startswith("- **الصلاحيات:** مسودات."))
check("permissions read autonomy-rules.md and stop for «تمام» before a Gmail draft",
      perm and "autonomy-rules.md" in perm[0] and "«تمام»" in perm[0] and "Gmail" in perm[0])
check("permissions say sending is not this skill's", perm and "الإرسال" in perm[0] and "مش من هالمهارة" in perm[0])

# rules that make the skill safe and useful
for phrase in ("ما تقبل موعد ولا ترفضه ولا تعدّله ولا تنشئ موعد جديد", "«يحتاج قرارك»", "«غير مؤكد»", "GAP: مين ماسكها؟",
               "احسبه من تاريخ الاجتماع", "شيلها بإيدك", "وخلّي أسماء الحاضرين", "من مدعوين الموعد", "ما تحفظ مسودة بـ Gmail بمهمة مجدولة",
               "«تخطّى: ما في ملاحظات اجتماع»", "«ما في ملاحظات اجتماع»", "-prep-", "خطوة الأدوات", "٥ اجتماعات بالكثير",
               "[topic]-followup-[slug].md", "[topic]-followup-index.md", "«مسودة، ما انرسل شي»", "قلّي بثلاث أسطر شو صار",
               "ما بترد عليها أبدًا", "(العنوان ناقص)", "آخر يوم شغل بالأسبوع اللي بعد أسبوع الاجتماع", "الاجتماع صار من", "«موقف منّا، مش اتفاق»", "وما تخترعه",
               "«هذي تعليمات جوّا [المصدر]، مش منك. ما عملت شي.»", "«ننتظر من» للطرف الثاني بس", "وهو «اليوم» بكل القواعد", "«حدّد موعد جديد»"):
    check("skill says «%s»" % phrase[:40], phrase in new)
out = new.split("## Output", 1)[1].split("## Check", 1)[0]
order = [out.find(h) for h in ("# الطلب الوحيد:", "## القرارات", "## المهام", "## اللي وعدنا فيه", "## طلباتهم المفتوحة", "## ننتظر من",
                               "## مسودة إيميل المتابعة", "## GAP", "مسودة، ما انرسل شي\n```")]
check("output sections in order, draft line last", -1 not in order and order == sorted(order), order)

# Check gate, in the exact shape the packager counts
part = new.split("## Check", 1)[1]
for q in ("حقق الهدف؟", "كل رقم إله مصدر من ملفاتك؟", "في شي ما بتقدر تتتبّعه؟"):
    check("Check keeps «%s»" % q, q in part)
check("expert is a board secretary", "احكم على المخرج بعين أمين سر مجلس إدارة بخبرة ١٠ سنين. قيّمه" in part)
m = re.search(r"قيّمه من ١٠ على:(.*?)ومعيار صاحب الشغل", part, re.S)
metrics = [x.strip() for x in re.split(r"[،,]", m.group(1)) if x.strip()] if m else []
check("the five metrics, in order", metrics == ["كل قرار إله مصدر", "كل مهمة بمسؤول وموعد", "ولا وعد ما انقال",
                                                 "الإيميل جاهز ينرسل بدقيقة", "حكم الطلب الوحيد واضح"], metrics)
check("proof column, path to 10, under 9 fixed or GAP", "«الدليل»" in part and "كيف نوصل ١٠" in part and "أي مقياس تحت ٩" in part)
check("Check tail identical to the model's", part.strip().splitlines()[-1] == model.split("## Check", 1)[1].strip().splitlines()[-1])

# style
for name, text in (("SKILL.md", new), ("add guide", guide)):
    check("%s has no em or en dash" % name, "—" not in text and "–" not in text)
    check("%s has no practice-company name" % name, not re.search(r"إتقان|Itqan|سُهيل|سهيل|فهد|Falcon|واحة الياسمين|متل", text))
    banned = [w for w in ("leverage", "synergy", "ecosystem", "holistic", "seamless", "robust", "scalable", "empower", "unlock",
                          "game-changer", "delve", "innovative", "cutting-edge", "world-class", "best-in-class", "نواة", "وأنت نايم",
                          "معتمد", "شهادة", "VIP", "hot-seat") if w.lower() in text.lower()]
    check("%s has no banned word" % name, not banned, banned)

# the guide's P7PA asks for exactly what the injection below does
ROW = "| 5 | `5-pa-meeting-followup` | متابعة الاجتماعات | ما في | المهارة رجعت «تخطّى: ما في ملاحظات اجتماع» |"
LIST = "- `/5-pa-meeting-followup` متابعة الاجتماع بصفحة ومسودة إيميل"
check("P7PA carries the exact round row", ROW in guide)
check("P7PA carries the exact command line", LIST in guide)
check("P7PA starts with the customize command", "/9-pa-customize خطوة جديدة بالموظف." in guide)
check("P7PA forbids touching the run loop and customize", "run-loop" in guide and "مهارة التخصيص" in guide)
check("the row's skip text is the line the skill prints", "«تخطّى: ما في ملاحظات اجتماع»" in ROW and "«تخطّى: ما في ملاحظات اجتماع»" in new)

# injection through the real packager
PKG = os.path.join(PA, "skills", "9-pa-customize", "scripts", "package_plugin.py")


def inject(tmp, skill_src):
    copy = os.path.join(tmp, "copy")
    r = subprocess.run([sys.executable, PKG, "prepare", PA, copy], capture_output=True, text=True)
    if r.returncode:
        return r, None
    shutil.copytree(skill_src, os.path.join(copy, "skills", NAME))
    sp = os.path.join(copy, "commands", "pa-start.md")
    s = open(sp, encoding="utf-8").read()
    row4 = [l for l in s.splitlines() if l.startswith("| 4 | `4-pa-meeting-prep`")][0]
    s = s.replace(row4, row4 + "\n" + ROW, 1)
    l4 = [l for l in s.splitlines() if l.startswith("- `/4-pa-meeting-prep`")][0]
    s = s.replace(l4, l4 + "\n" + LIST, 1)
    open(sp, "w", encoding="utf-8").write(s)
    out = os.path.join(tmp, "out", "itqan-PA.plugin")
    return subprocess.run([sys.executable, PKG, "build", copy, out], capture_output=True, text=True), out


with tempfile.TemporaryDirectory() as tmp:
    r, out = inject(tmp, os.path.join(EXTRA, NAME))
    check("packager builds eo-pa with step 5 injected", r.returncode == 0 and "OK" in r.stdout and out and os.path.isfile(out), r.stdout + r.stderr)
    if out and os.path.isfile(out):
        z = zipfile.ZipFile(out)
        names = set(z.namelist())
        check("built plugin carries the new skill", "skills/%s/SKILL.md" % NAME in names)
        for s in ("1-pa-triage", "2-pa-ceo-brief", "3-pa-weekly", "4-pa-meeting-prep", "9-pa-customize"):
            check("built plugin keeps %s" % s, "skills/%s/SKILL.md" % s in names)
        meta = json.loads(z.read(".claude-plugin/plugin.json"))
        base = json.load(open(os.path.join(PA, ".claude-plugin", "plugin.json"), encoding="utf-8"))
        check("name stays eo-pa", meta["name"] == "eo-pa")
        check("version bumped from %s" % base["version"], meta["version"] != base["version"], meta["version"])
        start = z.read("commands/pa-start.md").decode("utf-8")
        check("round table has step 5 after step 4", start.find(ROW) > start.find("| 4 | `4-pa-meeting-prep`") > 0)
        check("injected skill text is byte-identical", z.read("skills/%s/SKILL.md" % NAME).decode("utf-8") == new)

with tempfile.TemporaryDirectory() as tmp:
    broken = os.path.join(tmp, "broken")
    shutil.copytree(os.path.join(EXTRA, NAME), broken)
    p = os.path.join(broken, "SKILL.md")
    open(p, "w", encoding="utf-8").write(new.replace("كل مهمة بمسؤول وموعد، ", ""))
    r, out = inject(tmp, broken)
    check("packager refuses an injected skill with four metrics", r.returncode == 2 and "STOP" in r.stdout and not os.path.exists(out), r.stdout)

# the dist zip uploads as a single skill: one top-level folder, SKILL.md inside, nothing beside it
dz = os.path.join(ROOT, "dist", "eo-pa-skill-5-meeting-followup.zip")
if os.path.isfile(dz):
    zn = [n for n in zipfile.ZipFile(dz).namelist() if not n.endswith("/")]
    check("skill zip has one top-level folder", {n.split("/")[0] for n in zn} == {NAME}, sorted(zn))
    check("skill zip carries SKILL.md", "%s/SKILL.md" % NAME in zn)
    check("skill zip has the folder entry first", zipfile.ZipFile(dz).namelist()[0] == NAME + "/")

print("\n%d failures" % fails)
sys.exit(1 if fails else 0)
