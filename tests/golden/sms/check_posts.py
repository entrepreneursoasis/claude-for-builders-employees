"""Mechanical checks on a /1-sms-write output file, against linkedin-rules.md and humanize-check.md.
Usage: python3 tests/golden/sms/check_posts.py <posts.md> <brief.md> <facts.md>
Prints one line per post per rule, exit 1 on any FAIL. Voice match is judged by a person (checklist).
"""
import sys, re
posts_md, brief_md, facts_md = sys.argv[1:4]
text = open(posts_md, encoding="utf-8").read()
facts = open(facts_md, encoding="utf-8").read()
BANNED = r"leverage|synergy|ecosystem|holistic|seamless|robust|scalable|empower|unlock|game-changer|delve|innovative|cutting-edge|world-class|best-in-class|نواة|وأنت نايم|معتمد|شهادة|في عالم سريع التغير|تجدر الإشارة|لا شك أن|في الختام|نقلة نوعية|حلول مبتكرة|تمكين"
blocks = [b for b in text.split("\n---\n") if b.strip().startswith("## ") and "**المصدر:**" in b]
fails = 0
def check(name, ok, detail=""):
    global fails
    fails += not ok
    print("%s  %s %s" % ("PASS" if ok else "FAIL", name, detail))
check("3 posts", len(blocks) == 3, "(%d)" % len(blocks))
for n, b in enumerate(blocks, 1):
    body = b.split("\n", 1)[1].split("**المصدر:**")[0].strip()
    lines = [l for l in body.splitlines() if l.strip()]
    paras = [p for p in body.split("\n\n") if p.strip()]
    words = len(body.split())
    check("post %d hook <= 12 words" % n, len(lines[0].split()) <= 12, "(%d)" % len(lines[0].split()))
    check("post %d one CTA question, last line" % n, lines[-1].strip().endswith("؟") and sum(l.strip().endswith("؟") for l in lines[-2:]) == 1)
    check("post %d paragraphs <= 3 sentences" % n, all(len(re.findall(r"[.؟!]", p)) <= 3 for p in paras))
    check("post %d length 80 to 220 words" % n, 80 <= words <= 220, "(%d)" % words)
    check("post %d no dashes or banned words" % n, not re.search("[" + chr(0x2013) + chr(0x2014) + "]|" + BANNED, body, re.I))
    nums = re.findall(r"\d[\d,]*\.?\d*%?", body)
    missing = [x for x in nums if x.rstrip("%").replace(",", "") not in facts.replace(",", "") and x not in ("3",)]
    check("post %d every number is in the facts file" % n, not missing, str(missing) if missing else "")
sys.exit(1 if fails else 0)
