"""4-pa-meeting-prep: the frozen lines match 2-pa-ceo-brief character for character, the Check gate names the
expert and five metrics, the permissions line has a level, the description carries the trigger words, the round
table and closing list name the skill, and no dash character anywhere.
Usage: python3 tests/golden/pa/test_meeting_prep.py
"""
import os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PA = os.path.join(ROOT, "plugins", "eo-pa")
fails = 0


def check(name, ok, detail=""):
    global fails
    fails += not ok
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  " + str(detail)[:300]))


def read(*p):
    return open(os.path.join(*p), encoding="utf-8").read()


new = read(PA, "skills", "4-pa-meeting-prep", "SKILL.md")
model = read(PA, "skills", "2-pa-ceo-brief", "SKILL.md")


def line(text, mark):
    found = [l for l in text.splitlines() if l.startswith("- " + mark)]
    return found[0] if len(found) == 1 else None


# frozen lines: identical to the brief's, the skill name is the only difference where the line names it
for mark in ("**سطر الجولة:**", "**الدروس:**", "**مصدر الأوامر:**", "**INDEX.md:**", "**الصفحة:**"):
    a, b = line(new, mark), line(model, mark)
    check("frozen line %s identical to 2-pa-ceo-brief" % mark, a is not None and a == b, a)
a, b = line(new, "**مكان الملفات:**"), line(model, "**مكان الملفات:**")
check("**مكان الملفات:** identical apart from the skill name", a is not None and a == b.replace("2-pa-ceo-brief", "4-pa-meeting-prep"), a)
check("scheduled run opens its own folder with --scheduled", "new 4-pa-meeting-prep` (مهمة مجدولة: زيد `--scheduled`)" in new)

# frontmatter
fm = re.search(r"^---\n(.*?)\n---", new, re.S).group(1)
check("name is the folder name", re.search(r"^name: 4-pa-meeting-prep$", fm, re.M))
desc = re.search(r'^description: "(.*)"$', fm, re.M)
check("description is one quoted line", bool(desc))
for word in ("حضّرني للاجتماع", "جهّزني لاجتماع", "شو عندي بكرة", "meeting prep", "Calendar", "Gmail", "Drive", "مهمة مجدولة"):
    check("description has «%s»" % word, desc and word in desc.group(1))
check("frontmatter tools identical to the brief", re.search(r"^allowed-tools: .*$", fm, re.M).group(0) ==
      re.search(r"^allowed-tools: .*$", model, re.M).group(0))
check("argument hint takes a meeting and a date", re.search(r"^argument-hint: .*اسم الاجتماع.*YYYY-MM-DD", fm, re.M))

# sections in order
heads = re.findall(r"(?m)^## (\w+)$", re.sub(r"```.*?```", "", new, flags=re.S))
check("five sections in order", heads == ["Voice", "Rules", "Steps", "Output", "Check"], heads)

# permissions: one line, a level, the autonomy rules, no action offered outside the folder
perm = [l for l in new.splitlines() if l.startswith("- **الصلاحيات:**")]
check("one permissions line", len(perm) == 1, perm)
check("permissions line starts with a level", perm and any(perm[0][len("- **الصلاحيات:**"):].strip().startswith(v) for v in ("مسودات", "بموافقة", "لحاله")))
check("permissions level is مسودات and reads autonomy-rules.md", perm and perm[0].startswith("- **الصلاحيات:** مسودات.") and "autonomy-rules.md" in perm[0])
check("permissions offer no action outside the folder", perm and "ما في أفعال برا المجلد هون" in perm[0] and "ولا فعل برا المجلد" in perm[0])

# rules the brief asked for
for phrase in ("ما تقبل موعد ولا ترفضه ولا تعدّله ولا تنشئ موعد جديد", "وما ترسل ولا ترد على أي إيميل",
               "ما بيوعدوا بموعد أو سعر أو خصم أو ميزانية", "«غير مؤكد»", "٥ اجتماعات بالكثير", "آخر ٥ أيام",
               "all day", "focus time", "رفضها", "بعد ٦ المسا", "Asia/Riyadh", "`.ics`", "ما تأرشف مجلدات قديمة (`--scheduled` بيضمنها) وما تستنى حدا",
               "«ما في اجتماعات تحتاج تحضير»", "«تخطّى: ما في اجتماعات تحتاج تحضير»", "ووقّف بهالسطر (مش بسطر «ما في اجتماعات»)", "اللي خلص قبل الحين", "٧ أيام جاية", "`supplier-call-1100`", "[topic]-prep-[slug].md", "[topic]-prep-index.md", "«مسودة، ما انرسل شي»"):
    check("skill says «%s»" % phrase[:40], phrase in new)
out = new.split("## Output", 1)[1].split("## Check", 1)[0]
check("goal is the first line of the sheet", "```\n# هدف الاجتماع: " in out)
order = [out.find(h) for h in ("# هدف الاجتماع:", "## مين الحاضرين وشو يبي كل واحد", "## شو صار آخر مرة", "## أرقامنا بمصادرها",
                               "## ٣ أسئلة متوقعة وجوابنا المقترح", "## الطلب الوحيد اللي لازم نطلع فيه", "## GAP", "مسودة، ما انرسل شي\n```")]
check("output sections in the asked order, draft line last", -1 not in order and order == sorted(order), order)

# Check gate
part = new.split("## Check", 1)[1]
for q in ("حقق الهدف؟", "كل رقم إله مصدر من ملفاتك؟", "في شي ما بتقدر تتتبّعه؟"):
    check("Check keeps «%s»" % q, q in part)
check("expert is the CEO office manager", "احكم على المخرج بعين مدير مكتب رئيس تنفيذي بخبرة ١٠ سنين. قيّمه" in part)
m = re.search(r"قيّمه من ١٠ على:(.*?)ومعيار صاحب الشغل", part, re.S)
metrics = [x.strip() for x in re.split(r"[،,]", m.group(1)) if x.strip()] if m else []
check("the five metrics, in order", metrics == ["كل رقم إله مصدر", "ولا وعد بموعد أو سعر", "الأسئلة المتوقعة واقعية", "الطلب الواحد واضح", "تنقرأ بدقيقتين"], metrics)
check("question 7 is the sixth line", "معيار صاحب الشغل من سؤال ٧ بالموجز كسطر سادس" in part)
check("proof column, path to 10, under 9 fixed or GAP", "«الدليل»" in part and "كيف نوصل ١٠" in part and "أي مقياس تحت ٩" in part and "GAP:" in part)
check("Check tail identical to the brief's", part.strip().splitlines()[-1] == model.split("## Check", 1)[1].strip().splitlines()[-1])

# wiring
start = read(PA, "commands", "pa-start.md")
check("round table has step 4", "| 4 | `4-pa-meeting-prep` | تحضير الاجتماعات | ما في | سؤال ٣ بالموجز ما طلبها، أو المهارة رجعت «تخطّى: ما في اجتماعات تحتاج تحضير» |" in start)
check("closing list names the command", "- `/4-pa-meeting-prep` " in start)
check("INDEX template has the row", "| 4 | تحضير الاجتماعات | ما بدأ |" in read(PA, "workspace-template", "INDEX.md"))
for f in ("README.md", "README-AR.md", "CONNECTORS.md"):
    check("%s names the skill" % f, "4-pa-meeting-prep" in read(PA, f))

# style: no dash characters, no locked or banned words, no practice-company facts
for name, text in (("SKILL.md", new),):
    check("%s has no em or en dash" % name, "—" not in text and "–" not in text)
    check("%s has no practice-company name or number" % name, not re.search(r"إتقان|Itqan|سُهيل|فهد|Falcon|واحة الياسمين|متل", text))
    banned = [w for w in ("leverage", "synergy", "ecosystem", "holistic", "seamless", "robust", "scalable", "empower", "unlock",
                          "game-changer", "delve", "innovative", "cutting-edge", "world-class", "best-in-class", "نواة", "وأنت نايم",
                          "معتمد", "شهادة", "VIP", "hot-seat") if w.lower() in text.lower()]
    check("%s has no banned word" % name, not banned, banned)
print("\n%d failures" % fails)
sys.exit(1 if fails else 0)
