"""Every skill ends with the expert gate: «احكم على المخرج بعين <expert>», then exactly five metrics on the
«قيّمه من ١٠ على:» line before «ومعيار صاحب الشغل» (question 7 is the sixth line), and the rule that anything
under 9 is fixed or written as GAP. Customize may rename the expert and rewrite the metrics; it never removes the gate.
Usage: python3 tests/test_checks.py
"""
import sys, os, glob, re
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
QUESTIONS = ("حقق الهدف؟", "كل رقم إله مصدر من ملفاتك؟", "في شي ما بتقدر تتتبّعه؟")
TOOLS = "allowed-tools: Read, Write, Edit, Glob, Bash(python3:*), Bash(python:*), Bash(mkdir:*), Bash(ls:*)"
fails = 0
ALL = sorted(glob.glob(os.path.join(ROOT, "plugins", "*", "skills", "*", "SKILL.md")))
skills = [p for p in ALL if not os.path.basename(os.path.dirname(p)).endswith("-learn")]  # the shelf's learn skills are small utilities with no gate


def check(name, ok, detail=""):
    global fails
    fails += not ok
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  " + detail))


check("found the 14 gated skills", len(skills) == 14, str(len(skills)))
check("found the 3 learn skills", len(ALL) - len(skills) == 3, str(len(ALL) - len(skills)))
for p in skills:
    rel = os.path.relpath(p, ROOT)
    s = open(p, encoding="utf-8").read()
    check_part = s.split("## Check", 1)[1] if "## Check" in s else ""
    check("%s has a ## Check section" % rel, bool(check_part))
    check("%s keeps the three questions" % rel, all(q in check_part for q in QUESTIONS))
    expert = re.search(r"احكم على المخرج بعين ([^\n]+?)\. قيّمه", check_part)
    check("%s names an expert" % rel, bool(expert and expert.group(1).strip()))
    m = re.search(r"قيّمه من ١٠ على:(.*?)ومعيار صاحب الشغل", check_part, re.S)
    metrics = [x.strip() for x in re.split(r"[،,]", m.group(1)) if x.strip()] if m else []
    check("%s has exactly five metrics" % rel, len(metrics) == 5, "%d: %s" % (len(metrics), " | ".join(metrics)))
    check("%s keeps question 7 as the sixth line" % rel, "معيار صاحب الشغل من سؤال ٧" in check_part)
    check("%s fixes anything under 9 or writes GAP" % rel, "أي مقياس تحت ٩" in check_part and "GAP:" in check_part)
    check("%s has no old generic score line" % rel, "بعدها علامة من ١٠" not in s)
    check("%s shows the proof column" % rel, "«الدليل»" in check_part)
    check("%s pre-approves only the allowed tools" % rel, TOOLS in s.split("\n---\n", 1)[0])
print("\n%d failures" % fails)
sys.exit(1 if fails else 0)
